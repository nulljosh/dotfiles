#!/bin/zsh
# run JS (arg 1) in the dominos.ca tab
JS="$1" osascript -l JavaScript -e '
const s=Application("Safari"),js=$.NSProcessInfo.processInfo.environment.objectForKey("JS").js;
let r="no tab";for(const w of s.windows()){let t;try{t=w.tabs()}catch(e){continue}for(const x of t){if((x.url()||"").includes("dominos.ca")){r=s.doJavaScript(js,{in:x});break}}if(r!=="no tab")break}r'
