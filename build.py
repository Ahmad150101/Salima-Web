from pathlib import Path
import json,html,os,re
ROOT=Path(__file__).resolve().parent
D=json.loads((ROOT/'src/products.json').read_text(encoding='utf-8')); P=D['products']; C=D['categories']; B=D['brands']; SITE=json.loads((ROOT/'src/site.json').read_text(encoding='utf-8')); BASE=SITE['baseUrl'].rstrip('/'); SHOW_BRANDS=SITE.get('showBrands',True)
assert re.fullmatch(r'https://[a-zA-Z0-9.-]+',BASE), 'Set a valid HTTPS public domain'
E=lambda x:html.escape(str(x),quote=True)
T=lambda ar,en:en if L=='en' else ar
V=lambda obj,key:obj.get(key+('En' if L=='en' else 'Ar'),'')
CATS={x['id']:x for x in C}; PRODUCTS={x['id']:x for x in P}; TONES={'tissues':'#eacdd7','rice':'#ddbd8f','oils':'#f1d37e','canned':'#c9d2ae','tea':'#d9bd6e'}; REPS={'tissues':'tissues-mona','rice':'rice-aeroplane','oils':'oil-ukrainian','canned':'canned-tuna','tea':'salima-tea'}
L='ar'; CURRENT='index.html'; urls=[]
def path(page):return ('en/' if L=='en' else '')+page
def href(page):return ('/en/' if L=='en' else '/')+page.removeprefix('index.html') if page.startswith('index.html') else '/'+path(page)
def absolute(page,lang):return BASE+('/en/' if lang=='en' else '/')+('' if page=='index.html' else page)
def pic(p,i=0,attrs='loading="lazy"'):
 return f'<img src="/{E(p["images"][i])}" alt="{E(V(p,"name"))}" {attrs}>'
def produrl(p):return href('products/'+p['id']+'.html')
def caturl(c):return href('categories/'+c['id']+'.html')
def brandurl(b):return href('brands/'+b['id']+'.html')
def btn(label,url,outline=False):return f'<a class="btn{" out" if outline else ""}" href="{E(url)}">{E(label)} <span aria-hidden="true">{T("←","→")}</span></a>'
def eyebrow(text):return f'<span class="eyebrow">{E(text)}</span>'
def titleblock(k,h,p=''):return f'<div class="section-head"><div>{eyebrow(k)}<h2>{E(h)}</h2></div><p>{E(p)}</p></div>'
def logo():return f'<a class="logo" href="{href("index.html")}" aria-label="{T("سليمة – الرئيسية","Salima – Home")}"><img src="/assets/images/logo.png" alt="{T("شعار سليمة","Salima logo")}" width="109" height="58"></a>'
def nav():
 items=[('index.html',T('الرئيسية','Home')),('index.html#categories',T('أقسام المنتجات','Product categories')),('index.html#products',T('المنتجات','Products'))]
 if SHOW_BRANDS:items.append(('brands.html',T('العلامات','Brands')))
 items.append(('about.html',T('من نحن','About us')))
 return ''.join(f'<a href="{href(p)}">{E(n)}</a>' for p,n in items)
def header():
 other=absolute(CURRENT,'ar' if L=='en' else 'en').removeprefix(BASE)
 return f'<a class="skip" href="#main">{T("انتقل إلى المحتوى","Skip to content")}</a><div class="topline">{T("سليمة | محارم وأرز وزيوت ومعلبات وشاي","SALIMA / TISSUES · RICE · OILS · CANNED GOODS · TEA")}</div><header class="header"><div class="wrap nav">{logo()}<nav class="links" id="links" aria-label="{T("التنقل الرئيسي","Main navigation")}">{nav()}</nav><div class="tools"><a class="round" href="{other}" lang="{T("en","ar")}" hreflang="{T("en","ar")}">{T("EN","عربي")}</a><button class="round" id="theme" aria-label="{T("تبديل المظهر","Toggle theme")}" aria-pressed="false">◐</button><button class="round menu" id="menu" aria-expanded="false" aria-controls="links" aria-label="{T("القائمة","Menu")}">☰</button></div></div></header>'
def footer():return f'<footer class="foot"><div class="wrap"><div>{logo()}<p>{T("سليمة — إلى كل بيت فلسطيني","Salima — For Every Palestinian Home")}</p></div><div><nav>{nav()}</nav><div class="developer"><img src="/assets/images/ahmad-signature.png" alt="{T("توقيع المهندس أحمد جانم","Signature of Eng. Ahmad Janem")}" width="217" height="72" loading="lazy" decoding="async"><small>{T("تصميم وتطوير: المهندس أحمد جانم","Designed &amp; Developed by Eng. Ahmad Janem")}</small></div><small>© Salima · {E(BASE.removeprefix("https://"))}</small></div></div></footer>'
def brand():return {'@type':'Brand','@id':BASE+'/#brand','name':'سليمة','alternateName':'Salima','logo':BASE+'/assets/images/logo.png','url':BASE+'/'}
def org():return {'@type':'Organization','@id':BASE+'/#organization','name':'شركة وليد وشركاه','alternateName':'Waleed & Partners','url':BASE+'/','logo':BASE+'/assets/images/logo.png','brand':{'@id':BASE+'/#brand'}}
def breadcrumb_schema(parts):
 items=[{'@type':'ListItem','position':1,'name':T('الرئيسية','Home'),'item':absolute('index.html',L)}]
 for i,(name,url) in enumerate(parts,2):
  item={'@type':'ListItem','position':i,'name':name}
  if url:item['item']=BASE+url
  items.append(item)
 return {'@type':'BreadcrumbList','itemListElement':items}
def page(file,title,desc,body,image='assets/images/logo.png',schema=None,index=True):
 global CURRENT
 CURRENT=file; url=absolute(file,L); site=T('سليمة','Salima'); lang='ar' if L=='ar' else 'en'; direction=T('rtl','ltr'); full=title if file=='index.html' else title+' | '+site
 canonical=f'<link rel="canonical" href="{E(url)}">'+''.join(f'<link rel="alternate" hreflang="{l}" href="{E(absolute(file,ll))}">' for l,ll in [('ar','ar'),('en','en'),('x-default','ar')]) if index else ''
 if index:urls.append(url)
 structured=schema or {'@context':'https://schema.org','@graph':[org(),brand()]}
 if '@graph' in structured:
  types={node.get('@type') for node in structured['@graph']}
  if 'Organization' not in types:structured['@graph'].append(org())
  if 'Brand' not in types:structured['@graph'].append(brand())
 payload=json.dumps(structured,ensure_ascii=False).replace('<','\\u003c')
 head=f'''<!doctype html><html lang="{lang}" dir="{direction}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{E(full)}</title><meta name="description" content="{E(desc)}"><meta name="robots" content="{'index,follow,max-image-preview:large' if index else 'noindex,follow'}">{canonical}<meta property="og:site_name" content="Salima | سليمة"><meta property="og:title" content="{E(full)}"><meta property="og:description" content="{E(desc)}"><meta property="og:url" content="{E(url)}"><meta property="og:type" content="website"><meta property="og:locale" content="{T('ar_PS','en_US')}"><meta property="og:image" content="{E(BASE+'/'+image)}"><meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{E(full)}"><meta name="twitter:description" content="{E(desc)}"><meta name="twitter:image" content="{E(BASE+'/'+image)}"><meta name="theme-color" content="#f8f3ea"><link rel="icon" href="/assets/images/logo.png"><link rel="stylesheet" href="/css/style.css"><script type="application/ld+json">{payload}</script><script src="/js/site.js" defer></script></head>'''
 out=ROOT/path(file);out.parent.mkdir(parents=True,exist_ok=True);out.write_text(head+'<body>'+header()+'<main id="main">'+body+'</main>'+footer()+'</body></html>',encoding='utf-8')
def card(p,search=False):
 s=' '.join([p['nameAr'],p['nameEn'],p['typeAr'],p['typeEn'],CATS[p['category']]['nameAr'],CATS[p['category']]['nameEn'],*p['keywordsAr'],*p['keywordsEn'],'سليمة Salima']+(['مناديل ورقية محارم مكتبية facial tissues paper tissues office'] if p['category']=='tissues' else []))
 attr=f' data-product data-category="{E(p["category"])}" data-search="{E(s)}"' if search else ''
 specs=' · '.join(filter(None,[V(p,'weight'),V(p,'pieces')])) or V(p,'type')
 return f'<article class="product"{attr}><a class="product-image" href="{produrl(p)}">{pic(p)}</a><div class="product-info"><div><h3><a href="{produrl(p)}">{E(V(p,"name"))}</a></h3><small class="product-spec">{E(specs)}</small><p class="product-description">{E(V(p,"description"))}</p></div><a class="arrow" href="{produrl(p)}" aria-label="{E(V(p,"name"))}">{T("←","→")}</a></div></article>'
def grid(ps,search=False):return '<div class="grid">'+''.join(card(p,search) for p in ps)+'</div>'
def section(content,alt=False,ident=''):return f'<section class="section{" alt" if alt else ""}"'+(f' id="{ident}"' if ident else '')+f'><div class="wrap">{content}</div></section>'
def category(c,i):
 p=PRODUCTS[REPS[c['id']]];count=sum(x['category']==c['id'] for x in P)
 return f'<a class="category" style="--tone:{TONES[c["id"]]}" href="{caturl(c)}"><span class="number">0{i+1} / {count:02d}</span><h3>{E(V(c,"name"))}</h3><p>{E(V(c,"intro"))}</p>{pic(p)}<span class="arrow" aria-hidden="true">{T("←","→")}</span></a>'
def intro():return T('مواد غذائية مختارة بعناية، ومحارم بجودة عالية ولمسة ناعمة.','Carefully selected food products and high-quality tissues with a soft touch.')
def home():
 hp=PRODUCTS['tissues-mona']; rp=PRODUCTS['rice-aeroplane']; op=PRODUCTS['oil-ukrainian']; cp=PRODUCTS['canned-tuna']
 brand_stat=f'<div><b>{len(B):02}</b><small>{T("علامات تجارية","Brands")}</small></div>' if SHOW_BRANDS else ''
 hero=f'''<section class="hero"><div class="wrap hero-grid"><div class="reveal">{eyebrow(T('سليمة · SALIMA','SALIMA'))}<h1>{T('سليمة <em>— إلى كل بيت فلسطيني</em>','Salima <em>— For Every Palestinian Home</em>')}</h1><p>{E(intro())}</p><div class="actions">{btn(T('تصفح المنتجات','Browse products'),href('index.html#products'))}</div><div class="stats"><div><b>{len(P):02}</b><small>{T('منتج','Products')}</small></div><div><b>{len(C):02}</b><small>{T('أقسام المنتجات','Product categories')}</small></div>{brand_stat}</div></div><div class="hero-art reveal"><a class="hero-main" href="{produrl(hp)}">{pic(hp,attrs='fetchpriority="high"')}</a><div class="hero-secondary"><a href="{produrl(rp)}">{pic(rp,attrs='loading="eager"')}</a><a href="{produrl(op)}">{pic(op,attrs='loading="eager"')}</a></div><span class="hero-mark">SALIMA · 01 / 05</span></div></div></section>'''
 ribbon='<div class="ribbon"><div class="wrap">'+''.join(f'<span>{E(V(c,"name"))}</span>' for c in C)+'</div></div>'
 cats=section(titleblock(T('01 / أقسام المنتجات','01 / PRODUCT CATEGORIES'),T('اكتشف منتجاتنا','Discover our products'),T('تصفح القسم المناسب وتعرّف إلى كل منتج.','Explore each category and its products.'))+'<div class="category-grid">'+''.join(category(c,i) for i,c in enumerate(C))+'</div>',ident='categories')
 featured=section(titleblock(T('02 / مختارات سليمة','02 / EDITORIAL PICKS'),T('نظرة أقرب.','A closer look.'),T('تشكيلة مختارة من عالم سليمة.','Selected products from the Salima collection.'))+grid([hp,rp,op,cp]),True)
 filters=''.join(f'<button class="filter" data-filter="{i}" aria-pressed="{str(i=="all").lower()}">{E(n)}</button>' for i,n in [('all',T('الكل','All'))]+[(c['id'],V(c,'name')) for c in C])
 catalog=section(titleblock(T('03 / المنتجات','03 / PRODUCTS'),T('اكتشف جميع المنتجات.','Discover all products.'),T('ابحث بالعربية أو الإنجليزية عن اسم المنتج أو نوعه أو علامته.','Search in Arabic or English by name, type or brand.'))+f'<div class="toolbar"><input id="search" type="search" placeholder="{T("ابحث عن محارم، أرز، شاي...","Search tissues, rice, tea...")}" aria-label="{T("البحث عن المنتجات","Search products")}"><div class="filters">{filters}</div></div><p id="result" class="result" aria-live="polite">{len(P)} {T("منتج","products")}</p>'+grid(P,True)+f'<p id="empty" hidden>{T("لا توجد نتائج مطابقة. جرّب اسمًا آخر.","No matching products. Try another search.")}</p>',ident='products')
 story=section(f'<div class="story"><div class="story-panel">{eyebrow(T("04 / من هي سليمة؟","04 / WHO IS SALIMA?"))}<h2>{T("من هي سليمة؟","Who is Salima?")}</h2><p>{T("سليمة هي العلامة التجارية التابعة لشركة وليد وشركاه.","Salima is a brand of Waleed &amp; Partners.")}</p><a href="{href("about.html")}">{T("من نحن ←","About us →")}</a></div><div class="story-photo">{pic(PRODUCTS["tissues-maram"])}{pic(cp)}</div></div>',True)
 page('index.html',T('شركة سليمة | المحارم والمنتجات الغذائية','Salima | Tissues, Rice, Oils & Canned Goods'),intro(),hero+ribbon+cats+featured+catalog+story,hp['images'][0],{'@context':'https://schema.org','@graph':[org(),brand(),{'@type':'WebSite','@id':BASE+'/#website','name':'سليمة','alternateName':'Salima','url':BASE+'/','inLanguage':['ar','en'],'publisher':{'@id':BASE+'/#organization'},'about':{'@id':BASE+'/#brand'}}]})
def crumb(parts):return '<nav class="crumb" aria-label="Breadcrumb"><a href="'+href('index.html')+'">'+T('الرئيسية','Home')+'</a>'+''.join(' / '+(f'<a href="{u}">{E(n)}</a>' if u else E(n)) for n,u in parts)+'</nav>'
def pageintro(k,h,desc,parts):return f'<div class="wrap page-title">{crumb(parts)}{eyebrow(k)}<h1>{E(h)}</h1><p>{E(desc)}</p></div>'
def categorypage(c):
 ps=[p for p in P if p['category']==c['id']]; name=V(c,'name'); desc=V(c,'intro')+' '+T('تصفّح منتجات '+name+' من سليمة والمواصفات المتاحة.','Explore Salima '+name.lower()+' products and available specifications.')
 if c['id']=='tissues':desc=T('محارم ومناديل سليمة الورقية للمنزل والمكتب، بما في ذلك محارم مكتبية: منى، مرام، رانيا، هناء، دانيا وست الكل. استكشف العبوات والأوزان المتاحة.','Salima paper tissues for home and office: Mona, Maram, Rania, Hana, Dania and Set El Kol. Explore available pack sizes and weights.')
 schema={'@context':'https://schema.org','@graph':[{'@type':'CollectionPage','name':name,'description':desc,'url':absolute('categories/'+c['id']+'.html',L),'mainEntity':{'@type':'ItemList','itemListElement':[{'@type':'ListItem','position':i+1,'url':BASE+produrl(p)} for i,p in enumerate(ps)]}},breadcrumb_schema([(name,None)])]}
 page('categories/'+c['id']+'.html',(T('محارم ومناديل ورقية للمكتب والمنزل من سليمة','Salima Facial Tissues & Office Paper Tissues') if c['id']=='tissues' else name+T(' من سليمة',' from Salima')),desc,pageintro(T('مجموعة سليمة','SALIMA COLLECTION'),name,desc,[(name,None)])+section(grid(ps)),ps[0]['images'][0],schema)
def productpage(p):
 n=V(p,'name'); c=CATS[p['category']]; desc=V(p,'description'); specs=''.join(f'<div class="spec"><small>{E(label)}</small><strong>{E(val)}</strong></div>' for label,val in [(T('النوع','Type'),V(p,'type')),(T('الوزن','Weight'),V(p,'weight')),(T('عدد القطع','Pack count'),V(p,'pieces'))] if val)
 thumbs=''.join(f'<button class="thumb" data-image="/{E(im)}" aria-pressed="{str(i==0).lower()}" aria-label="{T("الصورة","Image")} {i+1}">{pic(p,i)}</button>' for i,im in enumerate(p['images'])) if len(p['images'])>1 else ''
 detail=f'<div class="wrap"><div class="page-title">{crumb([(V(c,"name"),caturl(c)),(n,None)])}</div><div class="detail"><div><button class="detail-image" id="zoom" style="border:0;padding:0;width:100%" aria-label="{T("تكبير الصورة","Zoom image")}">{pic(p,attrs="id=detail-img fetchpriority=high")}</button><div class="thumbs">{thumbs}</div><p class="note">{E(V(p,"imageNote"))}</p></div><div>{eyebrow(V(c,"name"))}<h1>{E(n)}</h1><h2>{E(V(p,"tagline"))}</h2><p>{E(desc)}</p><div class="specs">{specs}</div><div class="actions">{btn(T("استكشف القسم","Explore collection"),caturl(c))}<button class="btn out" id="share">{T("مشاركة المنتج","Share product")}</button></div><p id="share-status" role="status" class="note"></p></div></div></div><dialog id="lightbox" class="lightbox" aria-label="{T("صورة المنتج","Product image")}"><button id="close-zoom" aria-label="{T("إغلاق","Close")}">×</button><img id="zoom-img" alt=""></dialog>'
 related=[x for x in P if x['category']==p['category'] and x['id']!=p['id']][:4]
 schema={'@context':'https://schema.org','@graph':[{'@type':'WebPage','name':n,'description':desc,'url':absolute('products/'+p['id']+'.html',L),'primaryImageOfPage':BASE+'/'+p['images'][0]},breadcrumb_schema([(V(c,'name'),caturl(c)),(n,None)])]}
 page('products/'+p['id']+'.html',n+T(' – المنتجات',' – Products'),desc,detail+section(titleblock(T('من نفس المجموعة','RELATED PRODUCTS'),T('قد يهمك أيضاً','You may also like'))+grid(related),True),p['images'][0],schema)
def brands():
 cards=''
 for b in B:
  ps=[p for p in P if p['brand']==b['id']];cards+=f'<a class="brand" href="{brandurl(b)}">{pic(ps[0])}<div><h3>{E(V(b,"name"))}</h3><small>{E(V(CATS[b["category"]],"name"))} · {len(ps)} {T("منتج","product")}</small></div></a>'
  n=V(b,'name');desc=T('اكتشف منتجات '+n+' في كتالوج سليمة.','Discover '+n+' products in the Salima catalog.')
  page('brands/'+b['id']+'.html',n,desc,pageintro(T('العلامات التجارية','BRANDS'),n,desc,[(T('العلامات','Brands'),href('brands.html')),(n,None)])+section(grid(ps)),ps[0]['images'][0],index=SHOW_BRANDS)
 desc=T('تعرّف إلى العلامات التجارية الموجودة في كتالوج سليمة.','Discover the brands featured in the Salima catalog.')
 page('brands.html',T('العلامات التجارية','Brands'),desc,pageintro('SALIMA',T('علاماتنا التجارية','Our brands'),desc,[(T('العلامات','Brands'),None)])+section('<div class="brand-grid">'+cards+'</div>'),index=SHOW_BRANDS)
def about():
 desc=T('سليمة هي العلامة التجارية التابعة لشركة وليد وشركاه، وتضم المحارم والأرز والزيوت والمعلبات والشاي.','Salima is a brand of Waleed & Partners, offering tissues, rice, oils, canned goods and tea.')
 story=T('سليمة هي العلامة التجارية التابعة لشركة وليد وشركاه. تضم منتجات سليمة 17 منتجاً ضمن خمسة أقسام: المحارم، والأرز، والزيوت، والمعلبات، والشاي.','Salima is a brand of Waleed & Partners. Salima offers 17 products across five categories: tissues, rice, oils, canned goods and tea.')
 page('about.html',T('من نحن | سليمة وشركة وليد وشركاه','About Salima & Waleed & Partners'),desc,pageintro('SALIMA',T('من نحن','About us'),desc,[(T('من نحن','About us'),None)])+section(f'<div class="story"><div class="story-panel"><h2>{T("من هي سليمة؟","Who is Salima?")}</h2><p>{E(story)}</p></div><div class="story-photo">{pic(PRODUCTS["tissues-mona"])}{pic(PRODUCTS["rice-aeroplane"])}</div></div>')+section(titleblock(T('أقسام المنتجات','PRODUCT CATEGORIES'),T('منتجات سليمة','Salima products'),T('اختر قسماً للانتقال مباشرة إلى منتجاته ومواصفاته المتاحة.','Choose a category to view its products and available specifications.'))+'<div class="category-grid">'+''.join(category(c,i) for i,c in enumerate(C))+'</div>'))
def showcase():
 scenes=''.join(f'<section class="show-scene" style="background:{TONES[c["id"]]}" {"hidden" if i else ""}><div>{eyebrow("SALIMA / 0"+str(i+1))}<h2>{E(V(c,"name"))}</h2><p>{E(V(c,"intro"))}</p>{btn(T("اكتشف المجموعة","Explore collection"),caturl(c))}</div><div>{pic(PRODUCTS[REPS[c["id"]]],attrs="loading=eager")}</div></section>' for i,c in enumerate(C))
 page('showcase.html',T('العرض التفاعلي','Interactive showcase'),T('عرض تفاعلي لأقسام منتجات سليمة الخمسة.','Interactive presentation of Salima’s five product categories.'),f'<div class="wrap page-title"><h1>{T("منتجات سليمة","Salima products")}</h1><div id="stage">{scenes}</div><div class="show-controls"><button id="prev" class="round" aria-label="{T("السابق","Previous")}">{T("→","←")}</button><span id="slide-count" aria-live="polite"></span><button id="next" class="round" aria-label="{T("التالي","Next")}">{T("←","→")}</button><button id="full" class="btn out">{T("ملء الشاشة","Fullscreen")}</button></div></div>')
for L in ['ar','en']:
 home();[categorypage(c) for c in C];[productpage(p) for p in P];brands();about();showcase()
 page('404.html',T('الصفحة غير موجودة','Page not found'),T('الصفحة غير موجودة','Page not found'),section(f'<h1>{T("الصفحة غير موجودة","Page not found")}</h1>'+btn(T('الرئيسية','Home'),href('index.html'))),index=False)
# legacy query links: per-ID redirects on Vercel; accessible local fallback.
for L in ['ar','en']:
 page('product.html',T('دليل المنتجات','Product directory'),T('اختر المنتج من قائمة سليمة.','Select a product from the Salima catalog.'),section('<h1>'+T('دليل المنتجات','Product directory')+'</h1>'+grid(P)),index=False)
(ROOT/'robots.txt').write_text('User-agent: *\nAllow: /\nSitemap: '+BASE+'/sitemap.xml\n',encoding='utf-8')
(ROOT/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join('<url><loc>'+E(u)+'</loc></url>\n' for u in sorted(set(urls)))+'</urlset>\n',encoding='utf-8')
redirects=[{'source':'/product.html','has':[{'type':'query','key':'id','value':p['id']}],'destination':'/products/'+p['id']+'.html','permanent':True} for p in P]
redirects += [{'source':'/index.html','destination':'/','permanent':True},{'source':'/en/index.html','destination':'/en/','permanent':True}]
(ROOT/'vercel.json').write_text(json.dumps({'cleanUrls':False,'redirects':redirects,'headers':[{'source':'/assets/(.*)','headers':[{'key':'Cache-Control','value':'public, max-age=86400'}]}]},indent=2),encoding='utf-8')
print(f'Generated {len(set(urls))} indexable pages, bilingual catalog and redirects.')
