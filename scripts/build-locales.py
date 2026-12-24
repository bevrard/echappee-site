#!/usr/bin/env python3
"""Construit les pages EN/NL statiques depuis les pages françaises canoniques."""
from html.parser import HTMLParser
from html import escape, unescape
from urllib.parse import urljoin, urlsplit, urlunsplit, parse_qsl, urlencode
from pathlib import Path
import json, re

ROOT=Path(__file__).resolve().parents[1]
CATALOG=json.loads((ROOT/'locales/site.json').read_text())
PAGES=['index.html','confidentialite/index.html','suppression-des-donnees/index.html','support/index.html']
LANGUAGES=['fr','en','nl']
def route(page,lang):
 return ('/' if lang=='fr' else '/'+lang+'/')+('' if page=='index.html' else page.removesuffix('index.html'))
def text(value,lang):
 key=' '.join(value.split())
 if lang=='fr' or not any(c.isalpha() for c in key):return value
 if key not in CATALOG:raise ValueError('Traduction absente : '+key)
 return value[:len(value)-len(value.lstrip())]+CATALOG[key][lang]+value[len(value.rstrip()):]
def link(value,page,lang):
 parts=urlsplit(value)
 if parts.scheme in ['mailto','tel'] or value.startswith('#'):return value
 if parts.netloc in ['legend-161af.web.app','app.rouleur.club']:
  return urlunsplit(('https','app.rouleur.club',parts.path or '/',urlencode(dict(parse_qsl(parts.query),lang=lang)),parts.fragment))
 if parts.netloc=='shop.rouleur.club':return 'https://shop.rouleur.club'+('' if lang=='fr' else '/'+lang)+(parts.path if parts.path!='/' else '')
 if parts.netloc and parts.netloc!='rouleur.club':return value
 absolute=urljoin('/'+page.removesuffix('index.html'),parts.path or '/')
 if absolute.startswith('/assets/'):return ('https://rouleur.club' if parts.netloc else '')+absolute+('?' + parts.query if parts.query else '')
 if absolute in ['/','/confidentialite/','/suppression-des-donnees/','/support/']:
  local=('/' if lang=='fr' else '/'+lang+'/')+absolute.lstrip('/')
  return ('https://rouleur.club' if parts.netloc else '')+local+('#'+parts.fragment if parts.fragment else '')
 return value

class Localize(HTMLParser):
 def __init__(self,source,page,lang):
  super().__init__(convert_charrefs=False);self.source=source;self.page=page;self.lang=lang;self.edits=[];self.skip=0;self.lines=[0]
  for match in re.finditer('\n',source):self.lines.append(match.end())
 def position(self):
  line,column=self.getpos();return self.lines[line-1]+column
 def handle_starttag(self,tag,attrs):
  if tag in ['style','script']:self.skip+=1
  raw=self.get_starttag_text();new=raw
  for key,value in attrs:
   if value is None:continue
   replacement=value
   if key in ['href','src','poster']:replacement=link(value,self.page,self.lang)
   if tag=='html' and key=='lang':replacement=self.lang
   if key in ['alt','aria-label','title'] or tag=='meta' and key=='content' and any(v in ['description','og:title','og:description','og:image:alt','twitter:title','twitter:description','twitter:image:alt'] for k,v in attrs):replacement=text(value,self.lang)
   if tag=='meta' and key=='content' and ('property','og:locale') in attrs:replacement={'fr':'fr_FR','en':'en_GB','nl':'nl_BE'}[self.lang]
   if tag=='meta' and key=='content' and ('property','og:url') in attrs:replacement='https://rouleur.club'+route(self.page,self.lang)
   if replacement!=value:
    pattern=r'(?<![\w-])'+re.escape(key)+r'\s*=\s*([\"\'])(.*?)\1'
    new=re.sub(pattern,lambda m:key+'="'+escape(replacement,quote=True)+'"',new,count=1,flags=re.S)
  if new!=raw:self.edits.append((self.position(),self.position()+len(raw),new))
 def handle_startendtag(self,tag,attrs):self.handle_starttag(tag,attrs)
 def handle_endtag(self,tag):
  if tag in ['script','style']:self.skip-=1
 def handle_data(self,value):
  if self.skip or not value.strip():return
  translated=text(value,self.lang)
  if translated!=value:self.edits.append((self.position(),self.position()+len(value),escape(translated,quote=False)))
 def render(self):
  result=self.source
  for start,end,value in sorted(self.edits,reverse=True):result=result[:start]+value+result[end:]
  # Structured metadata is translated as JSON rather than as executable text.
  def jsonld(match):
   def transform(value):
    if isinstance(value,dict):return {k:(self.lang if k=='inLanguage' else transform(v)) for k,v in value.items()}
    if isinstance(value,list):return [transform(v) for v in value]
    if isinstance(value,str):
     if value in CATALOG:return CATALOG[value].get(self.lang,value)
     return link(value,self.page,self.lang) if value.startswith('https://rouleur.club/') else value
    return value
   return match[1]+json.dumps(transform(json.loads(match[2])),ensure_ascii=False,indent=2)+match[3]
  result=re.sub(r'(<script type="application/ld\+json">)(.*?)(</script>)',jsonld,result,flags=re.S)
  alternates='\n'.join('<link rel="alternate" hreflang="'+lang+'" href="https://rouleur.club'+route(self.page,lang)+'" />' for lang in LANGUAGES)
  result=result.replace('</head>',alternates+'\n<link rel="alternate" hreflang="x-default" href="https://rouleur.club'+route(self.page,'fr')+'" />\n<script src="/assets/language.js" defer></script>\n</head>')
  picker='<nav class="language-picker" aria-label="'+{'fr':'Langues','en':'Languages','nl':'Talen'}[self.lang]+'" style="display:flex;justify-content:flex-end;gap:16px;padding:12px 24px;font:inherit">'
  for lang,label in [('fr','Français'),('nl','Nederlands'),('en','English')]:picker+='<a data-language="'+lang+'" lang="'+lang+'" hreflang="'+lang+'" href="'+route(self.page,lang)+'"'+(' aria-current="page"' if lang==self.lang else '')+'>'+label+'</a>'
  result=result.replace('<body>','<body>\n'+picker+'</nav>',1)
  return result

def main():
 for page in PAGES:
  original=(ROOT/'locales/fr'/page).read_text()
  # Generated navigation/head markers stay outside the French canonical source.
  for lang in LANGUAGES:
   parser=Localize(original,page,lang);parser.feed(original)
   target=ROOT/('' if lang=='fr' else lang)/page
   target.parent.mkdir(parents=True,exist_ok=True);target.write_text(parser.render())
 # Root French pages remain independently editable; generated French copies are deployed at root.
 sitemap='<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
 for page in PAGES:
  for lang in LANGUAGES:sitemap+='  <url><loc>https://rouleur.club'+route(page,lang)+'</loc></url>\n'
 (ROOT/'sitemap.xml').write_text(sitemap+'</urlset>\n')
if __name__=='__main__':main()
