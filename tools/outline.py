"""Print a menu layout as an indented outline, for looking things up."""
import sys
import wnd
for f in sys.argv[1:]:
    l=wnd.load('reference/game/window/'+f); print('==',f,l.callbacks())
    def go(w,d):
        r=w.rect; ed=wnd.parse_draw(w.get('ENABLEDDRAWDATA','')); hd=wnd.unquote(w.get('HEADERTEMPLATE','""'))
        imgs=[i for i,_,_ in ed if i]
        cb=[wnd.unquote(w.get(k,'')) for k in('SYSTEMCALLBACK','INPUTCALLBACK','TOOLTIPCALLBACK','DRAWCALLBACK')]
        cb=[k+':'+c for k,c in zip('SITD',cb) if c.lower()not in('[none]','')]
        print('%s%s %s %s,%s %sx%s%s %s %s T=%s H=%s img=%s col=%s/%s %s%s'%('  '*d,w.type,w.name,r[0],r[1],r[2]-r[0],r[3]-r[1],'' if w.creation==(800,600) else '@%sx%s'%w.creation,'+'.join(x for x in w.status if x!='ENABLED'),'' if 'ENABLED' in w.status else 'DISABLED',wnd.unquote(w.get('TEXT','')),hd if hd.lower()!='[none]' else w.get('FONT'),imgs,ed[0][1] if ed and not imgs else '',ed[0][2] if ed and not imgs else '',cb,''.join(' '+k+'='+' '.join(w.get(k).split()) for k in('LISTBOXDATA','COMBOBOXDATA','SLIDERDATA','RADIOBUTTONDATA','STATICTEXTDATA','TEXTENTRYDATA','TABCONTROLDATA') if w.get(k))))
        for c in w.children: go(c,d+1)
    for w in l.windows: go(w,0)
