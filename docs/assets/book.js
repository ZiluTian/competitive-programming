'use strict';
const $=s=>document.querySelector(s);
const repo='https://github.com/ZiluTian/competitive-programming';
const escapeHTML=value=>String(value).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const readStore=(key,fallback)=>{try{return JSON.parse(localStorage.getItem('competitive-book:'+key))??fallback}catch{return fallback}};
const writeStore=(key,value)=>{try{localStorage.setItem('competitive-book:'+key,JSON.stringify(value))}catch{}};
let groups=[],metadata={},lessons=[];
let active=null,completed=new Set(readStore('completed',[])),searchTerm='',textLevel=readStore('textLevel',0),focusMode=false,dataReady=false;
const dayInfo={};
const lessonLabel=id=>{const lesson=lessons.find(item=>item.id===id);return lesson?String(lesson.number).padStart(2,'0'):String(id)};
const visibleLessons=()=>lessons.filter(lesson=>(lesson.day||1)===1);
const visibleGroups=()=>groups.filter(group=>(group.day||1)===1);
const S={
 brandSmall:'A TEAM HANDBOOK',searchPlaceholder:'Find a chapter…',noResults:'No matching chapters.<br>Try “BFS” or “knapsack”.',progressLabel:'Your reading progress',viewRepo:'View the repository ↗',crumbHandbook:'HANDBOOK',loading:'Opening the handbook…',footerTagline:'Understand the model. Verify the code.',footerLicense:'Book licensed under <a href="https://creativecommons.org/licenses/by-nc/4.0/" target="_blank" rel="noopener">CC BY-NC 4.0</a> <span class="footer-dot">·</span> code under <a href="https://github.com/ZiluTian/competitive-programming/blob/main/LICENSE">MIT</a>',metaDesc:'A C++-first handbook for ICPC-style team competitive programming: data structures, graph algorithms, dynamic programming, modeling, and computational geometry — every worked example fixture-tested.',
 theHandbook:'Book overview',homeEyebrow:'ICPC team handbook · Volume 1',continueReading:'Continue reading',openBook:'Open the handbook',heroResume:'Pick up where you left off',heroBegin:'Begin with Chapter 6',coverBrand:'COMPETITIVE PROGRAMMING',coverVolume:'Volume 01',coverAria:'A small graph: five vertices joined by seven edges',metaChapters:'chapters',metaParts:'parts',metaYou:'You',metaYouCode:'write the code',yourPath:'Your path through Volume 1',readModelVerify:'Read. Model. Verify.',partChapters1:'1 CHAPTER',partChaptersN:'{n} CHAPTERS',startChapter:'Start this chapter',learningContract:'The book’s discipline.',learningContractBody:'Every worked example in this book is fixture-tested before it appears: each solution compiles and passes its chapter’s test harness under code/ — exact-diff against official examples, stress-tested against independent oracles. Nothing is pasted unverified.',docTitle:'Competitive Programming · A Team’s Handbook',crumbVolume:'Volume 1',
 lessonEyebrow:' / CHAPTER {n}',minRead:'{n} MIN READ',motto:'READ → MODEL → IMPLEMENT',pillChapter:'CHAPTER {n}',focusHint:'← → Switch chapters · Esc Exit focus mode',keepIdea:'Keep this idea',atKeyboard:'At the keyboard',keyboardSteps:'Read the statement.<br>Model the structure.<br>Write the solution.<br>Run the fixture.',openSource:'Open the chapter source ↗',codeLangs:{cpp:'C++',bash:'Terminal',text:'Example'},copy:'⧉ Copy',copied:'✓ Copied',copyManual:'Select the code and copy it manually.',
 explainOwnWords:'Can you explain it in your own words?',markDone:'Mark this chapter complete when you’ve worked through its problems.',markComplete:'Mark complete',completed:'✓ Completed',pagerBack:'← Back',pagerPrev:'← Previous chapter',pagerNext:'Next chapter →',pagerContents:'Back to the contents ↗',chapterContents:'In this chapter',
 focusOn:'Focus mode · Use ← → to switch chapters',focusOff:'Contents restored',sizeNames:['Standard reading size','Large reading size','Extra-large reading size'],markedComplete:'Chapter marked complete',markedUnread:'Chapter marked unread',progressReset:'Reading progress reset',loadError:'Could not load the chapters.',bootTitle:'Let’s get the book open.',bootBody:'Serve this folder over HTTP, or read the chapters as Markdown in <a href="https://github.com/ZiluTian/competitive-programming/tree/main/chapters">the repository</a>.'
};
const T=(key,vars)=>{let s=S[key]??key;if(vars)for(const p in vars)s=s.split('{'+p+'}').join(vars[p]);return s};
const notify=message=>{const node=$('#toast');node.textContent=message;node.classList.add('visible');clearTimeout(notify.timer);notify.timer=setTimeout(()=>node.classList.remove('visible'),2200)};
function inline(text){
  const code=[];let t=String(text).replace(/`([^`]+)`/g,(_,value)=>{code.push(`<code class="inline-code">${escapeHTML(value)}</code>`);return `\u0000${code.length-1}\u0000`});
  t=escapeHTML(t).replace(/\*\*([^*]+)\*\*/g,'<strong>$1</strong>');
  t=t.replace(/\*(\S(?:[^*\n]*\S)?)\*/g,'<em>$1</em>');
  t=t.replace(/\[([^\]]+)\]\(([^)]+)\)/g,(_,label,url)=>{let href=url;if(!/^https?:\/\//.test(url)&&!url.startsWith('#')){href=repo+'/blob/main/'+url.replace(/^\.\//,'')};return `<a href="${href}" target="_blank" rel="noopener">${label}</a>`});
  return t.replace(/\u0000(\d+)\u0000/g,(_,i)=>code[Number(i)]);
}
function highlight(text,lang){
  if(lang==='text')return escapeHTML(text);
  const tokens=/(\/\/[^\n]*|#[^\n]*|"(?:[^"\\]|\\.)*"|'[^']*'|\b(?:const|auto|for|if|else|return|class|struct|public|private|protected|static|friend|switch|case|break|default|namespace|include|define|using|typename|template|inline|virtual|override|constexpr|nullptr|true|false|void|int|long|short|unsigned|signed|double|float|char|bool|while|do|goto|enum|union|typedef|new|delete|throw|try|catch|string|size_t|vector|pair|queue|priority_queue|deque|stack|set|map|unordered_set|unordered_map|sort|stable_sort|reverse|max|min|swap|make_pair|push_back|pop_back|emplace_back|resize|assign|begin|end|rbegin|rend|first|second|__int128|assert|printf|scanf|cout|cin|cerr|endl|main|gcd|__gcd|__builtin_popcount|__builtin_clz|__builtin_ctz|ll|ull|vi|vp|pb|eb|make|python3|diff|git|grep|wc|bash|sh|echo|cd|ls|cat)\b|(?:g|clang)\+\+|0x[0-9a-fA-F]+|\b\d+\b)/g;
  let html='',pos=0;for(const match of text.matchAll(tokens)){html+=escapeHTML(text.slice(pos,match.index));const value=match[0];let cls='token-keyword';if(value.startsWith('//')||(value.startsWith('#')&&lang!=='cpp'))cls='token-comment';else if(/^['"]/.test(value))cls='token-string';else if(/^\d/.test(value)||/^0x/.test(value))cls='token-number';html+=`<span class="${cls}">${escapeHTML(value)}</span>`;pos=match.index+value.length}return html+escapeHTML(text.slice(pos));
}
function renderBlocks(blocks){return blocks.map(block=>{
  if(block.type==='code')return `<div class="code-block"><div class="code-head"><span>${T('codeLangs')[block.language]||escapeHTML(block.language)}</span><button class="copy-button" type="button">${T('copy')}</button></div><pre><code>${highlight(block.text,block.language)}</code></pre></div>`;
  if(block.type==='heading'){const tag=block.level===3?'h3':block.level===4?'h4':'h2';return `<${tag} id="${escapeHTML(block.id||'')}">${inline(block.text)}</${tag}>`}
  if(block.type==='table')return `<div class="table-scroll"><table class="data-table"><thead><tr>${block.rows[0].map(cell=>`<th>${inline(cell)}</th>`).join('')}</tr></thead><tbody>${block.rows.slice(1).map(row=>`<tr>${row.map(cell=>`<td>${inline(cell)}</td>`).join('')}</tr>`).join('')}</tbody></table></div>`;
  if(block.type==='list'){const tag=block.ordered?'ol':'ul';return `<${tag}>${block.items.map(item=>`<li>${inline(item)}</li>`).join('')}</${tag}>`}
  if(block.type==='quote')return `<blockquote>${block.paras.map(paragraph=>`<p>${inline(paragraph)}</p>`).join('')}</blockquote>`;
  if(block.type==='rule')return '<hr class="section-rule">';
  return `<p>${inline(block.text)}</p>`;
}).join('')}
const tocItemHtml=(item,lessonId,cls)=>{const match=item.text.match(/^(\d+(?:\.\d+)*)\s+([\s\S]+)$/);return `<a class="${cls}" data-section="${item.id}" href="#lesson-${lessonId}/${item.id}">${match?`<span class="toc-num">${match[1]}</span><span>${escapeHTML(match[2])}</span>`:`<span>${escapeHTML(item.text)}</span>`}</a>`};
function renderNav(){
  const dayLessons=visibleLessons(),dayGroups=visibleGroups();
  $('#contents').innerHTML=`<a class="overview-link ${active===null?'active':''}" href="#overview" ${active===null?'aria-current="page"':''}><span>▤</span> ${T('theHandbook')}</a>`+dayGroups.map(group=>{
   const ids=group.ids.filter(id=>{const lesson=lessons.find(l=>l.id===id);return !searchTerm||JSON.stringify(lesson).toLowerCase().includes(searchTerm)||metadata[id].join(' ').toLowerCase().includes(searchTerm)});
   if(!ids.length)return '';
   return `<div class="nav-group"><div class="nav-group-label">${group.label}</div>${ids.map(id=>{const lesson=lessons.find(l=>l.id===id);const sections=active===id&&lesson.toc&&lesson.toc.length?`<div class="section-list" aria-label="Sections of chapter ${lesson.number}">${lesson.toc.map(item=>tocItemHtml(item,id,'section-link')).join('')}</div>`:'';return `<div class="nav-chapter"><a href="#lesson-${id}" class="chapter-link ${active===id?'active':''}" ${active===id?'aria-current="page"':''}><span class="chapter-number">${lessonLabel(id)}</span><span>${escapeHTML(metadata[id][0])}</span>${completed.has(id)?'<span class="chapter-check" aria-label="Completed">✓</span>':''}</a>${sections}</div>`}).join('')}</div>`;
  }).join('');
  $('#no-results').hidden=!searchTerm||Boolean($('#contents .chapter-link'));
  const count=dayLessons.filter(lesson=>completed.has(lesson.id)).length;
  $('#progress-count').textContent=`${count} / ${dayLessons.length}`;
  $('#progress-bar').style.width=`${dayLessons.length?count/dayLessons.length*100:0}%`;
  requestAnimationFrame(updateSpy);
}
function coverGraph(){return `<svg class="cover-graph" viewBox="0 0 300 190" aria-label="${T('coverAria')}"><g class="cover-edges" fill="none" stroke-width="1.4"><path d="M150 40 L70 95 M150 40 L230 95 M70 95 L110 158 M230 95 L190 158 M110 158 L190 158 M70 95 L190 158 M230 95 L110 158"/></g><g class="cover-nodes"><circle cx="150" cy="40" r="15"/><circle cx="70" cy="95" r="15"/><circle cx="230" cy="95" r="15"/><circle cx="110" cy="158" r="15"/><circle cx="190" cy="158" r="15"/></g><g class="cover-labels" font-size="10" text-anchor="middle"><text x="150" y="44">s</text><text x="70" y="99">a</text><text x="230" y="99">b</text><text x="110" y="162">c</text><text x="190" y="162">t</text></g></svg>`}
function renderHome(){
  active=null;$('#breadcrumb').textContent=T('crumbVolume');document.title=T('docTitle');
  const dayLessons=visibleLessons(),dayGroups=visibleGroups(),first=dayLessons.length?dayLessons[0].id:0;
  const saved=readStore('lastLesson',null),resume=Number.isInteger(saved)&&dayLessons.some(lesson=>lesson.id===saved);
  const home=(dayInfo[1]||{}).home||{};
  $('#view').innerHTML=`<div class="home"><div class="eyebrow">${T('homeEyebrow')}</div><section class="hero"><div><h1>${home.headline||'From fundamentals to contest-ready.'}</h1><p>${home.intro||''}</p><a class="primary-button" href="#lesson-${resume?saved:first}">${resume?T('continueReading'):T('openBook')} <span>↗</span></a><span class="hero-small">${resume?T('heroResume'):T('heroBegin')}</span></div><div class="cover-art"><div class="cover-top"><span>${T('coverBrand')}</span></div>${coverGraph()}<div class="cover-foot"><strong>${home.coverFoot||''}</strong><span>${T('coverVolume')}<br>C++ / ICPC</span></div></div></section><div class="book-meta"><span><strong>${dayLessons.length}</strong> ${T('metaChapters')}</span><span><strong>${dayGroups.length}</strong> ${T('metaParts')}</span><span><strong>C++</strong> STL-first</span><span><strong>${T('metaYou')}</strong> ${T('metaYouCode')}</span></div>${(()=>{const note=home.aside||{label:'Book status',text:(dayInfo[1]||{}).status||''};return `<aside class="callout"><div class="callout-label">${escapeHTML(note.label)}</div><p>${escapeHTML(note.text)}</p></aside>`})()}<section><div class="section-head"><h2>${T('yourPath')}</h2><span>${T('readModelVerify')}</span></div><div class="part-grid">${dayGroups.map(group=>`<a class="part-card" href="#lesson-${group.ids[0]}"><div><div class="part-index">${group.ids.length===1?T('partChapters1'):T('partChaptersN',{n:group.ids.length})}</div><h3>${escapeHTML(group.name)}</h3><p>${escapeHTML(group.description)}</p><div class="card-foot"><span>${T('startChapter')}</span><span>↗</span></div></div></a>`).join('')}</div></section><div class="principle"><p><strong>${T('learningContract')}</strong> ${T('learningContractBody')}</p></div></div>`;
  renderNav();
}
function renderLesson(id){
  const lesson=lessons.find(l=>l.id===id);if(!lesson){location.hash='overview';return}active=id;writeStore('lastLesson',id);
  const meta=metadata[id],group=groups.find(g=>g.ids.includes(id));
  const dayIDs=visibleLessons().map(l=>l.id),position=dayIDs.indexOf(id),firstID=dayIDs[0],lastID=dayIDs.at(-1),previousID=dayIDs[position-1],nextID=dayIDs[position+1];
  $('#breadcrumb').textContent=group.name;document.title=`${meta[0]} · Competitive Programming Handbook`;
  $('#view').innerHTML=`<div class="lesson-layout"><article class="lesson"><header class="lesson-heading"><div class="eyebrow">${group.label} <span>${T('lessonEyebrow',{n:lesson.number})}</span></div><h1>${escapeHTML(meta[0])}</h1><p class="lesson-summary">${escapeHTML(meta[1])}</p><div class="lesson-meta"><span>${T('minRead',{n:Math.max(2,Math.ceil(lesson.words/180))})}</span><span>${T('motto')}</span><span class="pill">${T('pillChapter',{n:lesson.number})}</span></div><div class="focus-hint">${T('focusHint')}</div></header><div class="lesson-body">${renderBlocks(lesson.blocks)}</div><div class="lesson-completion"><div><strong>${T('explainOwnWords')}</strong><p>${T('markDone')}</p></div><button id="complete-lesson" class="complete-button ${completed.has(id)?'done':''}">${completed.has(id)?T('completed'):T('markComplete')}</button></div><nav class="lesson-pager" aria-label="Adjacent chapters">${id===firstID?`<a class="pager-link prev" href="#overview"><span>${T('pagerBack')}</span>${T('theHandbook')}</a>`:`<a class="pager-link prev" href="#lesson-${previousID}"><span>${T('pagerPrev')}</span>${escapeHTML(metadata[previousID][0])}</a>`}${id===lastID?`<a class="pager-link next" href="#overview"><span>${T('pagerContents')}</span></a>`:`<a class="pager-link next" href="#lesson-${nextID}"><span>${T('pagerNext')}</span>${escapeHTML(metadata[nextID][0])}</a>`}</nav></article><aside class="margin-notes">${lesson.toc&&lesson.toc.length?`<nav class="chapter-toc" aria-label="${T('chapterContents')}"><span>${T('chapterContents')}</span>${lesson.toc.map(item=>tocItemHtml(item,id,'toc-link')).join('')}</nav>`:''}<span>${T('keepIdea')}</span><p><strong>${escapeHTML(meta[2])}</strong></p><span>${T('atKeyboard')}</span><p>${T('keyboardSteps')}</p><a class="repo-link" href="${repo}/blob/main/${meta[3]}" target="_blank" rel="noopener">${T('openSource')}</a></aside></div>`;
  renderNav();
  $('#complete-lesson').addEventListener('click',()=>{if(completed.has(id))completed.delete(id);else completed.add(id);writeStore('completed',[...completed]);renderNav();const button=$('#complete-lesson');button.classList.toggle('done',completed.has(id));button.textContent=completed.has(id)?T('completed'):T('markComplete');notify(completed.has(id)?T('markedComplete'):T('markedUnread'))});
  document.querySelectorAll('.copy-button').forEach(button=>button.addEventListener('click',async()=>{const text=button.closest('.code-block').querySelector('code').textContent;try{if(navigator.clipboard&&window.isSecureContext)await navigator.clipboard.writeText(text);else{const area=document.createElement('textarea');area.value=text;area.style.position='fixed';area.style.opacity='0';document.body.append(area);area.select();const ok=document.execCommand('copy');area.remove();if(!ok)throw Error()}button.textContent=T('copied');setTimeout(()=>{button.textContent=T('copy')},1700)}catch{notify(T('copyManual'))}}));
}
function closeMenu(){document.body.classList.remove('mobile-nav-open');$('#menu-toggle').setAttribute('aria-expanded','false')}
function scrollToSlug(slug,instant){const heading=document.getElementById(slug);if(!heading)return false;heading.scrollIntoView({behavior:instant?'instant':'smooth',block:'start'});return true}
function navigate(){if(!dataReady)return;const match=location.hash.match(/^#lesson-(\d+)(?:\/([A-Za-z0-9-]+))?$/);if(!match){renderHome();closeMenu();window.scrollTo({top:0,behavior:'instant'});return}renderLesson(Number(match[1]));closeMenu();const slug=match[2];if(slug&&scrollToSlug(slug,true)&&document.fonts)document.fonts.ready.then(()=>{if(active===Number(match[1])&&location.hash.endsWith('/'+slug))scrollToSlug(slug,true)});else if(!slug)window.scrollTo({top:0,behavior:'instant'});updateSpy()}
document.addEventListener('click',event=>{const link=event.target.closest('a[data-section]');if(!link||active===null)return;event.preventDefault();history.replaceState(null,'',`#lesson-${active}/${link.dataset.section}`);const heading=document.getElementById(link.dataset.section);if(heading)heading.scrollIntoView({behavior:'smooth',block:'start'});if(innerWidth<=720)closeMenu()});
let spyQueued=false;
function updateSpy(){spyQueued=false;if(active===null)return;const heads=[...document.querySelectorAll('.lesson-body h2')];if(!heads.length)return;let current=heads[0];for(const heading of heads){if(heading.getBoundingClientRect().top<=140)current=heading;else break}if(scrollY+innerHeight>=document.documentElement.scrollHeight-40)current=heads.at(-1);document.querySelectorAll('a[data-section]').forEach(link=>{const on=link.dataset.section===current.id;link.classList.toggle('active',on);if(on)link.setAttribute('aria-current','true');else link.removeAttribute('aria-current')})}
window.addEventListener('scroll',()=>{if(!spyQueued){spyQueued=true;requestAnimationFrame(updateSpy)}},{passive:true});
$('#search').addEventListener('input',event=>{searchTerm=event.target.value.toLowerCase().trim();renderNav()});
$('#menu-toggle').addEventListener('click',()=>{const open=document.body.classList.toggle('mobile-nav-open');$('#menu-toggle').setAttribute('aria-expanded',String(open))});$('#scrim').addEventListener('click',closeMenu);
$('#focus-toggle').addEventListener('click',()=>{focusMode=!focusMode;document.body.classList.toggle('focus-mode',focusMode);$('#focus-toggle').setAttribute('aria-pressed',String(focusMode));notify(focusMode?T('focusOn'):T('focusOff'))});
$('#theme-toggle').addEventListener('click',()=>{const value=document.documentElement.dataset.theme==='dark'?'light':'dark';document.documentElement.dataset.theme=value;writeStore('theme',value)});
const applyTextSize=()=>{document.documentElement.style.setProperty('--reading',['16px','18px','20px'][textLevel]);$('#text-size').setAttribute('aria-label',`${T('sizeNames')[textLevel]}`)};
$('#text-size').addEventListener('click',()=>{textLevel=(textLevel+1)%3;writeStore('textLevel',textLevel);applyTextSize();notify(T('sizeNames')[textLevel])});
$('#reset-progress').addEventListener('click',()=>{visibleLessons().forEach(lesson=>completed.delete(lesson.id));writeStore('completed',[...completed]);renderNav();if(active!==null){$('#complete-lesson').classList.remove('done');$('#complete-lesson').textContent=T('markComplete')}notify(T('progressReset'))});
window.addEventListener('hashchange',navigate);
document.addEventListener('keydown',event=>{if(['INPUT','TEXTAREA','SELECT'].includes(document.activeElement.tagName))return;if(event.key==='/'){event.preventDefault();if(innerWidth<=720){document.body.classList.add('mobile-nav-open');$('#menu-toggle').setAttribute('aria-expanded','true')}$('#search').focus()}if(event.key==='Escape'){closeMenu();if(focusMode)$('#focus-toggle').click()}if(focusMode&&active!==null){const ordered=visibleLessons().map(lesson=>lesson.id),position=ordered.indexOf(active);if(event.key==='ArrowRight'&&position<ordered.length-1)location.hash=`lesson-${ordered[position+1]}`;if(event.key==='ArrowLeft'&&position>0)location.hash=`lesson-${ordered[position-1]}`}});
function loadBook(){
  groups=[];metadata={};
  $('#view').innerHTML=`<div class="loading">${T('loading')}</div>`;
  fetch('assets/volume1.json',{cache:'no-cache'}).then(response=>{if(!response.ok)throw Error(T('loadError'));return response.json()}).then(volume=>{
   lessons=volume.lessons;dayInfo[volume.day]=volume;
   volume.lessons.forEach(lesson=>{metadata[lesson.id]=[lesson.title,lesson.summary,lesson.takeaway,lesson.source]});
   groups=volume.groups.map(group=>({...group,day:volume.day}));
   completed=new Set([...completed].filter(id=>lessons.some(l=>l.id===id)));
   dataReady=true;navigate();
  }).catch(error=>{$('#view').innerHTML=`<div class="home"><h1>${T('bootTitle')}</h1><p>${escapeHTML(error.message)}</p><p>${T('bootBody')}</p></div>`});
}
document.documentElement.dataset.theme=readStore('theme','light');
applyTextSize();
loadBook();
