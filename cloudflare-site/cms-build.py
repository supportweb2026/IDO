"""Extract an editable catalogue while preserving the existing site layout."""
from html.parser import HTMLParser
from pathlib import Path
import html, json, re

ROOT=Path(__file__).resolve().parent
OUT=ROOT/'dist'
VOID=set('area base br col embed hr img input link meta param source track wbr'.split())
SKIP=set('script style svg noscript'.split())
class Node:
    def __init__(self,tag='',attrs=None): self.tag=tag; self.attrs=dict(attrs or []); self.children=[]
    def text(self): return ''.join(c if isinstance(c,str) else c.text() for c in self.children)
    def find(self,tag):
        if self.tag==tag:return self
        for c in self.children:
            if isinstance(c,Node):
                result=c.find(tag)
                if result:return result
    def serialize(self):
        if not self.tag:return ''.join(c if isinstance(c,str) else c.serialize() for c in self.children)
        attrs=''.join(' '+k+(('="'+html.escape(str(v),quote=True)+'"') if v is not None else '') for k,v in self.attrs.items())
        return '<'+self.tag+attrs+'>'+('' if self.tag in VOID else ''.join(c if isinstance(c,str) else c.serialize() for c in self.children)+'</'+self.tag+'>')
class Tree(HTMLParser):
    def __init__(self,s):
        super().__init__(convert_charrefs=False);self.root=Node();self.stack=[self.root];self.feed(s)
    def handle_starttag(self,t,a):
        n=Node(t,a);self.stack[-1].children.append(n)
        if t not in VOID:self.stack.append(n)
    def handle_endtag(self,t):
        for i in range(len(self.stack)-1,0,-1):
            if self.stack[i].tag==t:self.stack=self.stack[:i];return
    def handle_startendtag(self,t,a):self.handle_starttag(t,a);self.handle_endtag(t)
    def handle_data(self,d):self.stack[-1].children.append(d)
    def handle_entityref(self,n):self.stack[-1].children.append('&'+n+';')
    def handle_charref(self,n):self.stack[-1].children.append('&#'+n+';')
    def handle_decl(self,d):self.stack[-1].children.append('<!'+d+'>')

catalog={'version':1,'templates':{},'pages':[],'assets':[]}
def editable(node,tid,label):
    fields=[]
    def field(value,kind,label):
        key='f'+str(len(fields));fields.append({'id':key,'value':html.unescape(value),'type':kind,'label':label});return key
    def walk(n):
        if n.tag in SKIP or n.attrs.get('aria-hidden')=='true':return
        if n.tag=='img' and n.attrs.get('src'):
            key=field(n.attrs['src'],'image','Image');n.attrs['src']='{{'+key+'}}';n.attrs['data-ido-field']='{{key:'+key+'}}'
            if 'alt'in n.attrs:
                key=field(n.attrs['alt'],'text','Description de l’image');n.attrs['alt']='{{'+key+'}}'
        if n.tag=='a' and n.attrs.get('href'):
            key=field(n.attrs['href'],'url','Destination du lien');n.attrs['href']='{{'+key+'}}';n.attrs['data-ido-link']='{{key:'+key+'}}'
        if n.attrs.get('placeholder'):
            key=field(n.attrs['placeholder'],'text','Texte du champ');n.attrs['placeholder']='{{'+key+'}}'
        out=[]
        for c in n.children:
            if isinstance(c,Node):walk(c);out.append(c)
            elif html.unescape(c).strip() and re.search(r'[\wÀ-ÿ]',html.unescape(c)):
                value=html.unescape(c); key=field(value,'text',{'h1':'Titre principal','h2':'Titre de section','h3':'Sous-titre','p':'Paragraphe','li':'Élément de liste','small':'Précision','option':'Choix du formulaire','label':'Libellé'}.get(n.tag,'Texte'))
                if n.tag in ['option','textarea','title']:out.append('{{'+key+'}}')
                else:
                    span=Node('ido-text',[('data-ido-field','{{key:'+key+'}}')]);span.children=['{{'+key+'}}'];out.append(span)
            else:out.append(c)
        n.children=out
    walk(node)
    catalog['templates'][tid]={'id':tid,'label':label,'html':node.serialize(),'fields':fields}

titles={'/':'Accueil','/solutions/':'Nos solutions','/sites-internet/':'Sites & tarifs','/cloud-maintenance/':'Cloud & maintenance','/stakk/':'STAKK','/snec/':'SNEC','/a-propos/':'À propos','/contact/':'Contact','/confidentialite/':'Confidentialité'}
default={'values':{},'pages':[],'theme':{'accent':'#21b7e3','background':'#080e1b'},'contact':{'phone1':'+241 77 97 02 55','phone2':'+241 66 53 96 98','address':'Quartier Louis, Libreville','hours':'Lundi au vendredi · 08h00 – 17h30'},'revision':0}
for index,(path,name) in enumerate(titles.items()):
    file=OUT/path.strip('/')/'index.html' if path!='/' else OUT/'index.html'
    tree=Tree(file.read_text(encoding='utf-8')).root
    header=tree.find('header');footer=tree.find('footer');main=tree.find('main');head=tree.find('head')
    if index==0:
        editable(header,'header','Navigation & logo');editable(footer,'footer','Pied de page')
    header.children=['{{HEADER_CONTENT}}'];footer.children=['{{FOOTER_CONTENT}}']
    sections=[]
    for i,n in enumerate(c for c in main.children if isinstance(c,Node)):
        tid=('home'if path=='/'else path.strip('/'))+'-'+str(i)
        heading=n.find('h2') or n.find('h1') or n.find('h3')
        label=html.unescape(heading.text()).strip()[:90] if heading else ('Bandeau des expertises' if 'ticker' in n.attrs.get('class','') else 'Section '+str(i+1))
        editable(n,tid,label)
        sections.append({'template':tid,'instance':tid,'visible':True})
    main.children=['{{MAIN_CONTENT}}']
    title=tree.find('title');original_title=html.unescape(title.text());title.children=['{{PAGE_TITLE}}']
    desc=''
    for n in head.children:
        if isinstance(n,Node):
            if n.tag=='meta' and n.attrs.get('name')=='description':desc=n.attrs.get('content','');n.attrs['content']='{{PAGE_DESCRIPTION}}'
            if n.tag=='meta' and n.attrs.get('property')=='og:title':n.attrs['content']='{{PAGE_TITLE}}'
            if n.tag=='meta' and n.attrs.get('property')=='og:description':n.attrs['content']='{{PAGE_DESCRIPTION}}'
            if n.tag=='meta' and n.attrs.get('property')=='og:url':n.attrs['content']='{{PAGE_CANONICAL}}'
            if n.tag=='link' and n.attrs.get('rel')=='canonical':n.attrs['href']='{{PAGE_CANONICAL}}'
    shell=tree.serialize()
    # Replace complete shared regions instead of duplicating outer tags.
    shell=re.sub(r'<header[^>]*>\{\{HEADER_CONTENT\}\}</header>','{{HEADER}}',shell)
    shell=re.sub(r'<footer[^>]*>\{\{FOOTER_CONTENT\}\}</footer>','{{FOOTER}}',shell)
    page={'id':'p'+str(index),'path':path,'name':name,'title':original_title,'description':html.unescape(desc),'enabled':True,'sections':sections}
    catalog['pages'].append({**page,'shell':shell});default['pages'].append(page)

# Safe, code-free section blocks available in every page.
blocks={
 'new-text':'<section class="section wrap"><p class="eyebrow">Votre rubrique</p><h2>Votre titre</h2><p>Présentez votre activité, votre offre ou une information importante.</p></section>',
 'new-photo':'<section class="section wrap"><div class="split"><div><p class="eyebrow">Votre rubrique</p><h2>Votre titre</h2><p>Un texte pour accompagner votre image.</p><a class="btn primary" href="/contact/">Nous contacter <span aria-hidden="true">↗</span></a></div><figure class="editorial-photo"><img src="/assets/collaboration.webp" alt="Image de présentation" width="1200" height="800" loading="lazy"></figure></div></section>',
 'new-callout':'<section class="section wrap"><div class="offer-banner"><div><p class="eyebrow">Votre offre</p><h2>Un titre qui donne envie d’en savoir plus.</h2><p>Expliquez ce que vous proposez.</p><a class="btn primary" href="/contact/">Parlons-en <span aria-hidden="true">↗</span></a></div></div></section>'}
for key,markup in blocks.items():editable(Tree(markup).root.children[0],key,{'new-text':'Texte & titre','new-photo':'Texte avec image','new-callout':'Mise en avant & bouton'}[key])
for p in sorted((OUT/'assets').iterdir()):
    if p.suffix.lower()in ['.webp','.jpg','.png','.svg','.pdf'] and p.name!='logo-original.svg':catalog['assets'].append({'id':p.name,'name':p.name,'url':'/assets/'+p.name,'type':'document' if p.suffix=='.pdf' else 'image','size':p.stat().st_size})
catalog['default']=default
(ROOT/'cms-catalog.json').write_text(json.dumps(catalog,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
print('CMS catalogue:',len(catalog['pages']),'pages,',len(catalog['templates']),'sections,',sum(len(t['fields'])for t in catalog['templates'].values()),'editable fields')
