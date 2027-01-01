import re,html,sys
for f in sys.argv[1:]:
    t=open(f,encoding='utf8',errors='ignore').read(); t=re.sub(r'<script.*?</script>|<style.*?</style>|<nav.*?</nav>|<svg.*?</svg>','',t,flags=re.S); t=re.sub(r'\s+',' ',html.unescape(re.sub('<[^>]+>',' ',t))); print('=====',f,len(t)); i=max(0,t.find('dolphin')-900) if 'mb' in f else t.find('Taunsa'); print(t[i:i+6500])
