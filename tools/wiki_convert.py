#!/usr/bin/env python3
"""Generates wiki/mediawiki/*.wiki from wiki/github/*.md, so that both versions stay in step.

    python3 tools/wiki_convert.py

Write the Markdown version, run this, then tools/wiki_check.py. It handles the markup the articles use: headings, tables, lists,
bold, italics, code, links and the "Categories:" line. A two-column table with an empty second heading at the top is the infobox.
"""
import re,os,glob
R=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'wiki','')
def inl(s):
    codes=[]
    s=re.sub(r'`([^`]+)`',lambda m:(codes.append(m[1]),'\0%d\0'%(len(codes)-1))[1],s)
    def link(m):
        t,u=m[1],m[2]
        if u.endswith('.md') and '://' not in u:
            p=u[:-3].replace('-',' '); p='Main Page' if p=='Home' else p
            return '[[%s]]'%p if p==t else '[[%s|%s]]'%(p,t)
        return '[%s %s]'%(u,t)
    s=re.sub(r'\[([^\]]+)\]\(([^)]+)\)',link,s)
    s=re.sub(r'\*\*([^*]+)\*\*',r"'''\1'''",s)
    s=re.sub(r'(?<!\*)\*([^*\s][^*]*)\*',r"''\1''",s)
    return re.sub('\0(\\d+)\0',lambda m:'<code>%s</code>'%codes[int(m[1])],s)
for f in sorted(glob.glob(R+'github/*.md')):
    name=os.path.basename(f)[:-3]; out=[]; L=open(f,encoding='utf-8').read().rstrip('\n').split('\n')
    i=0; first=True
    while i<len(L):
        l=L[i]
        if l.startswith('# '): i+=2; continue
        if m:=re.match(r'(##+) (.*)',l): out.append('%s %s %s'%('='*len(m[1]),m[2],'='*len(m[1])))
        elif l.startswith('|'):
            T=[]
            while i<len(L) and L[i].startswith('|'): T.append([c.strip() for c in L[i].strip().strip('|').split('|')]) if not re.match(r'^[|\s:-]+$',L[i]) else None; i+=1
            info=first and len(T[0])==2 and T[0][1]==''
            first=False
            if info:
                out+=['{| class="wikitable" style="float: right; width: 22em; margin: 0 0 1em 1em;"','! colspan="2" | '+inl(T[0][0])]
                for a,b in T[1:]: out+=['|-','! scope="row" style="text-align: left;" | '+inl(a),'| '+inl(b)]
            else:
                out+=['{| class="wikitable"','! '+' !! '.join(inl(c) if c else '&nbsp;' for c in T[0])]
                for r in T[1:]: out+=['|-','| '+' || '.join(inl(c) if c else '&nbsp;' for c in r)]
            out.append('|}'); continue
        elif l.startswith('Categories: '): out+=['[[Category:%s]]'%c.strip() for c in l[12:].split(',')]
        elif l.startswith('- '):
            t=l[2:]
            while i+1<len(L) and L[i+1].startswith('  '): i+=1; t+=' '+L[i].strip()
            out.append('* '+inl(t))
        elif m:=re.match(r'\d+\. (.*)',l): out.append('# '+inl(m[1]))
        elif l:
            while i+1<len(L) and L[i+1] and not re.match(r'[#|]|- |\d+\. |Categories: ',L[i+1]): i+=1; l+=' '+L[i]
            out.append(inl(l))
        else: out.append('')
        i+=1
    t='Main_Page' if name=='Home' else name.replace('-','_')
    open(R+'mediawiki/%s.wiki'%t,'w',encoding='utf-8').write('\n'.join(out)+'\n')
