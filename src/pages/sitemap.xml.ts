import {getCollection} from 'astro:content';
const origin='https://montelr.github.io';
export async function GET(){
  const base=['/','/about/','/projects/','/case-studies/','/evaluation-lab/','/resume/','/contact/'];
  const projects=(await getCollection('projects')).map(item=>`/projects/${item.id}/`);
  const cases=(await getCollection('cases')).map(item=>`/case-studies/${item.id}/`);
  const routes=[...base,...projects,...cases].sort();
  const xml='<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+routes.map(route=>`  <url><loc>${origin}${route}</loc></url>`).join('\n')+'\n</urlset>\n';
  return new Response(xml,{headers:{'Content-Type':'application/xml; charset=utf-8'}});
}
