/* Actual imagegen sprites. Five confirmed body outfits only.
 * No substitute outfit or generated animation interpolation. */
(function(global){
 'use strict';
 const M={"version":3,"order":["N","NE","E","SE","S","SW","W","NW"],"scale":0.3,"waterline":8,"cadence":["A","A","B","B","B","A"],"atlasSize":[1536,2048],"assets":{"default":{"file":"default.webp","frames":{"A":[{"r":[24,59,336,393],"o":[168,391],"heading":"N"},{"r":[413,60,326,391],"o":[171,390],"heading":"NE"},{"r":[805,53,309,405],"o":[154,384],"heading":"E"},{"r":[1180,54,327,403],"o":[134,399],"heading":"SE"},{"r":[24,558,335,419],"o":[168,420],"heading":"S"},{"r":[427,565,297,406],"o":[168,402],"heading":"SW"},{"r":[807,562,305,411],"o":[154,385],"heading":"W"},{"r":[1176,571,336,393],"o":[156,394],"heading":"NW"}],"B":[{"r":[15,1083,353,393],"o":[178,391],"heading":"N"},{"r":[397,1085,357,389],"o":[169,389],"heading":"NE"},{"r":[786,1088,347,383],"o":[155,383],"heading":"E"},{"r":[1173,1082,342,396],"o":[133,397],"heading":"SE"},{"r":[35,1583,313,418],"o":[160,419],"heading":"S"},{"r":[416,1590,320,403],"o":[192,401],"heading":"SW"},{"r":[791,1598,338,388],"o":[189,386],"heading":"W"},{"r":[1186,1595,315,394],"o":[183,394],"heading":"NW"}]}},"leather":{"file":"leather.webp","frames":{"A":[{"r":[23,60,337,392],"o":[169,391],"heading":"N"},{"r":[413,61,325,389],"o":[170,389],"heading":"NE"},{"r":[805,53,310,405],"o":[156,384],"heading":"E"},{"r":[1181,55,326,402],"o":[134,398],"heading":"SE"},{"r":[25,557,334,421],"o":[168,420],"heading":"S"},{"r":[427,565,297,406],"o":[168,402],"heading":"SW"},{"r":[808,562,304,412],"o":[154,386],"heading":"W"},{"r":[1176,571,336,394],"o":[156,394],"heading":"NW"}],"B":[{"r":[15,1083,353,394],"o":[178,392],"heading":"N"},{"r":[398,1085,356,389],"o":[169,389],"heading":"NE"},{"r":[786,1088,347,383],"o":[155,383],"heading":"E"},{"r":[1173,1082,342,396],"o":[133,397],"heading":"SE"},{"r":[35,1583,313,418],"o":[160,419],"heading":"S"},{"r":[416,1590,320,403],"o":[192,402],"heading":"SW"},{"r":[790,1598,339,387],"o":[190,385],"heading":"W"},{"r":[1185,1595,317,394],"o":[184,394],"heading":"NW"}]}},"common_war":{"file":"common_war.webp","frames":{"A":[{"r":[24,59,336,393],"o":[168,391],"heading":"N"},{"r":[413,61,326,390],"o":[171,390],"heading":"NE"},{"r":[805,54,309,404],"o":[154,384],"heading":"E"},{"r":[1181,54,325,403],"o":[133,399],"heading":"SE"},{"r":[24,559,335,418],"o":[168,419],"heading":"S"},{"r":[428,565,296,405],"o":[168,401],"heading":"SW"},{"r":[807,563,306,410],"o":[154,384],"heading":"W"},{"r":[1176,572,336,392],"o":[156,393],"heading":"NW"}],"B":[{"r":[15,1083,354,393],"o":[178,391],"heading":"N"},{"r":[397,1085,358,389],"o":[170,389],"heading":"NE"},{"r":[786,1088,347,383],"o":[155,383],"heading":"E"},{"r":[1173,1081,342,397],"o":[133,397],"heading":"SE"},{"r":[35,1583,313,417],"o":[160,419],"heading":"S"},{"r":[416,1590,320,403],"o":[192,401],"heading":"SW"},{"r":[790,1598,339,387],"o":[189,385],"heading":"W"},{"r":[1186,1595,315,394],"o":[183,394],"heading":"NW"}]}},"common_arc":{"file":"common_arc.webp","frames":{"A":[{"r":[23,59,337,393],"o":[169,391],"heading":"N"},{"r":[412,61,327,390],"o":[171,390],"heading":"NE"},{"r":[805,53,310,405],"o":[155,384],"heading":"E"},{"r":[1181,55,326,402],"o":[134,398],"heading":"SE"},{"r":[25,558,333,419],"o":[168,420],"heading":"S"},{"r":[428,565,296,406],"o":[168,402],"heading":"SW"},{"r":[807,562,305,411],"o":[154,385],"heading":"W"},{"r":[1176,571,336,393],"o":[157,394],"heading":"NW"}],"B":[{"r":[15,1083,353,393],"o":[178,391],"heading":"N"},{"r":[397,1085,357,389],"o":[170,389],"heading":"NE"},{"r":[786,1088,347,383],"o":[155,383],"heading":"E"},{"r":[1173,1081,342,397],"o":[133,397],"heading":"SE"},{"r":[35,1583,313,417],"o":[160,419],"heading":"S"},{"r":[416,1590,320,404],"o":[192,402],"heading":"SW"},{"r":[791,1598,338,387],"o":[189,385],"heading":"W"},{"r":[1186,1595,315,393],"o":[183,394],"heading":"NW"}]}},"common_mag":{"file":"common_mag.webp","frames":{"A":[{"r":[23,59,337,394],"o":[169,391],"heading":"N"},{"r":[413,60,326,392],"o":[171,390],"heading":"NE"},{"r":[805,54,310,404],"o":[155,383],"heading":"E"},{"r":[1181,55,326,402],"o":[134,398],"heading":"SE"},{"r":[25,558,334,419],"o":[168,419],"heading":"S"},{"r":[427,565,298,406],"o":[170,402],"heading":"SW"},{"r":[807,562,306,411],"o":[154,385],"heading":"W"},{"r":[1176,571,336,393],"o":[156,393],"heading":"NW"}],"B":[{"r":[16,1083,352,393],"o":[173,390],"heading":"N"},{"r":[395,1085,362,389],"o":[173,388],"heading":"NE"},{"r":[787,1087,345,386],"o":[154,383],"heading":"E"},{"r":[1173,1082,342,396],"o":[133,396],"heading":"SE"},{"r":[30,1583,324,418],"o":[163,419],"heading":"S"},{"r":[418,1591,316,401],"o":[187,400],"heading":"SW"},{"r":[791,1598,338,387],"o":[186,383],"heading":"W"},{"r":[1179,1596,330,392],"o":[193,393],"heading":"NW"}]}}}};
 const urls=new URL('.',document.currentScript.src);
 const cache=new Map();
 function choose({gear={},cls,face=2,jail=false,storyOverride=false}={}){
   if(jail||storyOverride||face!==2||gear.h||gear.g||gear.b)return null;
   if(!gear.a)return 'default';
   if(!gear.a.r&&gear.a.lv<6)return 'leather';
   const rank=['common','magic','rare','legend'][Math.min(3,gear.a.r|0)];
   const key=rank+'_'+cls;
   return Object.hasOwn(M.assets,key)?key:null;
 }
 function get(key){
   let img=cache.get(key);
   if(!img){img=new Image();img.src=new URL(M.assets[key].file,urls).href;cache.set(key,img)}
   return img;
 }
 function draw(g,pose,state){
   const key=choose(state);
   if(!key||!Number.isInteger(pose.dir)||pose.dir<0||pose.dir>7)return false;
   const phase=pose.rowing?M.cadence[Math.max(0,pose.frame|0)%6]:'A';
   const f=M.assets[key].frames[phase][pose.dir],i=get(key);
   if(!i.complete||i.naturalWidth!==M.atlasSize[0]||i.naturalHeight!==M.atlasSize[1])return false;
   const [x,y,w,h]=f.r,[ox,oy]=f.o,z=M.scale;
   // Fixed hull baseline; not scaled by each frame's bbox. Oars never set anchor.
   g.drawImage(i,x,y,w,h,-ox*z,M.waterline-oy*z,w*z,h*z);
   return true;
 }
 function preload(){for(const key of Object.keys(M.assets))get(key)}
 global.ROWBOAT_RUNTIME={choose,draw,preload,manifest:M};preload();
})(window);
