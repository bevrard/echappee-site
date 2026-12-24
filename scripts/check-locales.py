"""Vérifie les pages statiques et leurs liens locaux sans accès réseau."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit
ROOT=Path(__file__).resolve().parents[1]
class Page(HTMLParser):
 def __init__(self):super().__init__();self.lang=None;self.links=[];self.alternates=[];self.picker=[];self.canonical=[];self.meta={}
 def handle_starttag(self,tag,attrs):
  a=dict(attrs)
  if tag=='html':self.lang=a['lang']
  if tag=='link' and a.get('rel')=='canonical':self.canonical.append(a['href'])
  if tag=='meta':self.meta[a.get('name',a.get('property'))]=a.get('content')
  if tag=='a' and 'data-language' in a:self.picker.append(a['data-language'])
  if tag=='link' and a.get('rel')=='alternate':self.alternates.append(a.get('hreflang'))
  for key in ['href','src','poster']:
   if a.get(key):self.links.append(a[key])
for lang in ['fr','en','nl']:
 for path in ['index.html','confidentialite/index.html','suppression-des-donnees/index.html','support/index.html']:
  file=ROOT/('' if lang=='fr' else lang)/path
  page=Page();page.feed(file.read_text())
  assert page.lang==lang,file
  url='https://rouleur.club/'+('' if lang=='fr' else lang+'/')+('' if path=='index.html' else path.removesuffix('index.html'))
  assert page.canonical==[url],(file,page.canonical)
  assert page.meta.get('og:url')==url,file
  assert page.meta.get('description'),file
  assert page.meta.get('og:locale')=={'fr':'fr_FR','en':'en_GB','nl':'nl_BE'}[lang],file
  assert set(page.picker)=={'fr','en','nl'},file
  assert set(page.alternates)=={'fr','en','nl','x-default'},file
  for value in page.links:
   url=urlsplit(value)
   if url.scheme or url.netloc or not url.path:continue
   local=(ROOT/url.path.lstrip('/')) if url.path.startswith('/') else file.parent/url.path
   assert local.is_file() or (local/'index.html').is_file(),(file,value)
print('12 pages FR/EN/NL : langues, alternatives SEO et liens locaux vérifiés.')
