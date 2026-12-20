'use strict';
// Original pixel rooms. Geometry in a shared 480 × 288 pixel grid, no remote assets.
window.IslandArt=(()=>{
 const palettes=[
   ['#151735','#323667','#515394','#776eef','#74ecff','#243568','#3a4a83','#655699'],
   ['#302339','#7f453c','#ae6744','#ea7a45','#ffdb74','#975337','#ad643e','#723f41'],
   ['#122e44','#306684','#66a6c1','#40b0b1','#8ffff0','#4b8499','#5797a8','#356582'],
   ['#302333','#743d42','#a96845','#c55442','#ffcc72','#9a6247','#ab7151','#76483a'],
   ['#302340','#7d537a','#d5878d','#ee7794','#ffd489','#aa7360','#bb826b','#a0566d'],
   ['#291e36','#604057','#8e6273','#984d80','#ffda83','#80514b','#966354','#6b384d'],
   ['#1d3043','#356254','#6d9973','#439a85','#ffd375','#9f6541','#ae774e','#725141']
 ];
 function paint(canvas,i,count=0,active=-1,mode=0){
   const [black,wall,light,accent,gold,floor,tile,shade]=palettes[i];
   const c=canvas.getContext('2d');
   const cream='#fff3ce',wood='#be7852',dark='#60394c',metal='#92aabc',deep='#292741';
   const rect=(x,y,w,h,color)=>{c.fillStyle=color;c.fillRect(Math.round(x),Math.round(y),Math.round(w),Math.round(h));};
   const edge=(x,y,w,h,color,edge=black,n=2)=>{rect(x,y,w,h,edge);rect(x+n,y+n,w-n*2,h-n*2,color);};
   function box(x,y,w,h,top,side=shade){
     rect(x+2,y+h-1,w,3,'#09051f33');edge(x,y,w,h,side);rect(x+2,y+2,w-4,Math.max(2,h*.38),top);
     rect(x+3,y+2,w-6,1,'#fff7ce77');
   }
   function stroke(x,y,u,v,color,r=1){
     const steps=Math.max(Math.abs(x-u),Math.abs(y-v),1);
     for(let s=0;s<=steps;s++)rect(x+(u-x)*s/steps,y+(v-y)*s/steps,r,r,color);
   }
   function disc(x,y,r,color){
     for(let t=-r;t<=r;t++){const a=Math.floor(Math.sqrt(r*r-t*t));rect(x-a,y+t,a*2+1,1,color);}
   }
   function glow(x,y,r,col){
     const g=c.createRadialGradient(x,y,2,x,y,r);g.addColorStop(0,col+'80');g.addColorStop(1,col+'00');
     rect(x-r,y-r,r*2,r*2,g);
   }
   function gem(x,y,k,col=gold){
     for(let j=-k;j<=k;j++)rect(x-k+Math.abs(j),y+j,(k-Math.abs(j))*2+1,1,col);
     rect(x-1,y-2,2,2,cream);
   }
   function star(x,y,color){
     rect(x-2,y,5,1,color);rect(x,y-2,1,5,color);rect(x,y,1,1,cream);
   }
   function lamp(x,y){
     rect(x-1,0,2,y,black);edge(x-7,y,14,6,wood);edge(x-6,y+4,12,15,'#ffb335');
     rect(x-2,y+6,4,10,'#ffffc2');rect(x-7,y+16,14,3,black);glow(x,y+10,30,'#ffc652');
   }
   function plant(x,y,r=1){
     edge(x-8*r,y-6*r,16*r,10*r,wood);rect(x-5*r,y-r,8*r,2*r,'#faad6d');
     edge(x-10*r,y-9*r,20*r,6*r,'#e59455');
     for(let a=-1;a<=1;a++){
       let m=x+a*8*r,n=y-(a?14:21)*r;
       rect(m-5*r,n-4*r,11*r,11*r,'#296656');rect(m-4*r,n-6*r,9*r,9*r,a?'#49a369':'#68bc55');
       rect(m-3*r,n-5*r,5*r,3*r,'#b5dd65');
     }
   }
   function books(x,y,n=9){
     const hues=['#ec855a','#57bdaf','#e6ba6d','#9282cd','#e76563','#90a8d8'];
     let u=x;
     for(let j=0;j<n;j++){
       const w=4+(j%2)*2,h=9+(j*3)%7;
       rect(u,y-h,w,h,hues[(j+Math.floor(x))%6]);rect(u+1,y-h+2,w-2,1,cream);rect(u,y-3,w,1,deep);u+=w+1;
     }
   }
   function bottle(x,y,col,n=1){
     rect(x-4*n,y-11*n,9*n,11*n,metal);rect(x-2*n,y-16*n,5*n,7*n,metal);rect(x-3*n,y-16*n,7*n,n,cream);
     rect(x-3*n,y-8*n,7*n,7*n,col);rect(x-2*n,y-10*n,n,6*n,'#fffde8');rect(x+n,y-6*n,n,n,cream);
   }
   function cog(x,y,r,col,bearing=0){
     for(let j=0;j<8;j++){
       const a=Math.PI/4*j+bearing;
       rect(x+Math.cos(a)*r-r/5,y+Math.sin(a)*r-r/5,r*.46,r*.46,col);
     }
     disc(x,y,r,col);disc(x,y,Math.floor(.6*r),black);disc(x,y,Math.floor(.32*r),col);disc(x,y,2,cream);
   }
   function shelf(x,y,w=75){
     box(x,y,w,75,light,black);
     for(let j=0;j<3;j++){
       const v=y+24+j*22;
       rect(x+4,v-18,w-8,18,wall);
       if(i===2||i===1&&j===2){
         for(let t=0;t<5;t++)bottle(x+12+t*12,v,['#51dfee','#ed6587','#ffb341','#87e495'][(j+t)%4]);
       }else if(i===6){
         for(let t=0;t<4;t++){box(x+6+t*16,v-14,15,14,'#eac07c','#b56b4e');rect(x+10+t*16,v-10,7,3,cream);}
       }else if(i===1){
         for(let t=0;t<3;t++)cog(x+16+t*21,v-9,6,[metal,gold,wood][t]);
       }else books(x+6,v,10);
       rect(x+2,v,w-4,3,light);rect(x+3,v,w-6,1,wood);
     }
   }
   function print(x,y,w,h,night=false){
     edge(x,y,w,h,gold);edge(x+3,y+3,w-6,h-6,night?'#182551':'#78c7e3');
     disc(x+w*.72,y+h*.34,5,night?'#fffadc':'#ffe58f');
     for(let a=0;a<w-10;a++){
       const m=Math.max(2,Math.round(h*.5-Math.abs(w*.39-a)*.8));
       rect(x+5+a,y+h-5-m,1,m,night?'#4c5288':'#5888a1');
       const n=Math.max(2,Math.round(h*.31-Math.abs(w*.64-a)*.5));
       rect(x+5+a,y+h-5-n,1,n,night?'#756ab6':'#4c997b');
     }
   }
   function page(x,y,w=26,h=20){
     edge(x,y,w,h,cream,dark,1);
     for(let a=0;a<3;a++)rect(x+3,y+4+a*4,w-7-a%2*4,1,'#a37362');
     rect(x+4,y+2,5,1,accent);
   }
   // Floor boards, border, rug, and a walk-out threshold.
   rect(0,0,480,288,black);
   for(let y=96,r=0;y<288;y+=12,r++){
     const width=i===2?24:48;
     for(let x=-width*(r%2)/2;x<480;x+=width){
       rect(x,y,width-1,11,Math.abs((x+7*r)%5)<2?floor:tile);
       rect(x+3,y+2,width-9,1,'#faecd31c');
       if(i!==2)rect(x+9,y+8,13,1,'#150c2817');
     }
   }
   rect(0,98,480,10,'#10062144');
   edge(74,144,332,79,accent,shade,4);
   edge(80,150,320,67,shade,gold,1);
   for(let x=86;x<398;x+=14){gem(x,155,2);gem(x,212,2);}
   for(let x=90;x<396;x+=8)rect(x,223,3,4,accent);
   rect(211,214,58,74,shade);rect(214,215,2,73,gold);rect(264,215,2,73,gold);
   for(let k=0;k<3;k++)box(206-k*5,263+k*9,68+k*10,10,light,wall);
   // Back wall and exhibit surround.
   rect(0,0,480,99,wall);
   for(let y=0;y<94;y+=9)for(let x=-(y%2)*12;x<480;x+=24){
     rect(x,y,23,8,(x+y)%7?'#0b15301d':'#ffeed50d');
   }
   if(i===0||i===6)for(const x of [26,369])print(x,13,85,72,i===0);
   else if(i===4){for(const x of [17,65,370,418])print(x,24,44,48,x===65||x===418);}
   else for(const x of [26,379])shelf(x,13);
   for(const x of [8,112,355,459]){
     box(x,0,13,103,light,shade);rect(x+4,6,2,88,light);
     box(x-3,84,19,19,light,wall);rect(x-1,87,15,2,gold);
   }
   for(const x of [6,456]){rect(x,103,18,185,black);rect(x+3,103,12,185,wall);rect(x+4,103,2,185,light);}
   edge(133,4,214,90,light,black,3);
   edge(139,10,202,78,i===0?'#101c4b':deep,black,2);
   rect(144,13,192,2,light);
   // Seven distinct exhibits. Each step changes the object on the wall.
   if(i===0){
     for(let j=0;j<68;j++){
       const x=147+j*47%186,y=19+(j*j*13+j*3)%59;
       if(j%12===0)star(x,y,light);else rect(x,y,1,1,cream);
     }
     disc(170,38,14,'#f7d78d');disc(176,34,12,'#101c4b');
     const pts=[[201,55],[225,33],[256,57],[284,29],[305,46]];
     pts.forEach(([x,y],j)=>{
       if(j&&j<=count+1)stroke(...pts[j-1],x,y,gold,2);
       gem(x,y,j===count+1?5:3,j<=count+1?gold:light);
     });
     for(let j=0;j<5;j++)rect(171+j*5,78-j*4,9,6,metal);
   }else if(i===1){
     for(let y=19;y<84;y+=9)for(let x=144;x<336;x+=9)rect(x,y,1,1,light);
     for(let j=0;j<3;j++){
       const x=182+j*56;stroke(x,52,x+32,52,light,3);
       cog(x,49,j===1?21:17,j<count?gold:[wood,metal,accent][j],mode*.16);
     }
     for(const x of [149,326])rect(x,19,3,58,light);
   }else if(i===2){
     for(let j=0;j<3;j++){
       const x=182+j*57;
       edge(x-14,23,28,52,'#233b5c',metal,3);rect(x-17,21,34,5,cream);
       const height=j<count?40:12+j*5,col=['#68e4cd','#ff8f93','#fae77d'][j];
       rect(x-10,72-height,20,height,col);rect(x-8,28,2,39,'#d8fcffa0');
       for(let a=0;a<4;a++)rect(x+a*3-5,69-(a*7+mode*3)%height,2,2,cream);
       glow(x,71,12,col);
     }
   }else if(i===3){
     for(let k=0;k<2;k++){
       const x=159+k*82;edge(x,23,81,54,'#f7dfad',wood,2);
       rect(x+6,30,35,5,accent);
       for(let j=0;j<7;j++)rect(x+7,40+j*4,48+j*13%23,2,j<count*2+1?dark:'#debe98');
     }
     stroke(284,64,307,24,black,4);stroke(286,58,306,26,cream,6);stroke(293,55,310,30,light,4);
   }else if(i===4){
     rect(148,19,184,60,'#fff2d5');rect(159,26,1,46,shade);rect(159,71,144,1,shade);
     for(let k=0;k<2;k++){
       const y=k?65:33,c0=k?'#327eb3':'#e7674f',y2=k?29:61;
       for(let j=0;j<132;j++){
         const x=166+j,v=y+(y2-y)*j/131+Math.sin(j/25)*5;
         if(!k||count<2||j%11<7)rect(x,v,2,2,c0);
         if(count&&!(j%32)){if(k)rect(x-2,v-2,6,6,c0);else disc(x,Math.round(v),3,c0);}
       }
       if(count===3){c.fillStyle=c0;c.font='bold 11px monospace';c.fillText(k?'A':'B',306,y2+1);}
     }
   }else if(i===5){
     const dy=(3-count)*3;
     rect(237,27,7,47,gold);rect(208,74,66,4,wood);stroke(181,35+dy,299,35-dy,gold,3);gem(240,32,7);
     for(const k of [-1,1]){
       const x=240+48*k,y=36-dy*k;
       stroke(x,y,x-19,y+20,cream);stroke(x,y,x+19,y+20,cream);
       rect(x-20,y+20,41,3,gold);rect(x-14,y+23,29,3,wood);
     }
   }else{
     rect(150,19,178,60,'#f1d593');
     for(let a=0;a<13;a++)rect(150+a*14,19,1,60,'#d6b97e');
     for(let a=1;a<5;a++)rect(150,19+12*a,178,1,'#d6b97e');
     const pts=[[170,57],[214,34],[258,58],[306,36]];
     pts.forEach(([x,y],j)=>{
       if(j)stroke(...pts[j-1],x,y,j<=count?accent:wood,2);
       disc(x,y,6,j<=count?accent:wood);disc(x,y,3,cream);
     });
   }
   for(let j=0;j<3;j++){edge(218+16*j,94,12,6,j<count?gold:black,light,1);}
   lamp(117,24);lamp(361,24);
   for(const x of [35,444]){plant(x,116);plant(x,259);box(x-9,179,18,32,light,wall);gem(x,191,4);}
   // Three walk-up workbenches and room-specific tools.
   for(let j=0;j<3;j++){
     const x=128+j*112,y=j===1?151:175;
     rect(x-32,y+1,66,6,'#261c373c');
     box(x-30,y-15,60,20,light,shade);rect(x-25,y-5,50,3,wood);
     if(i===0){
       stroke(x-10,y-12,x,y-29,metal,3);stroke(x+10,y-12,x,y-29,metal,3);
       stroke(x-10,y-30,x+8,y-39,accent,7);rect(x+8,y-42,6,12,gold);rect(x-13,y-31,5,7,cream);
     }else if(i===1){cog(x-9,y-26,9,gold);cog(x+10,y-21,6,metal);}
     else if(i===2){bottle(x-12,y-12,'#47e8c3');bottle(x+5,y-12,['#fd9c67','#92cae4','#ff78ac'][j],2);}
     else if(i===3){books(x-20,y-13,4);page(x+6,y-29,17,16);}
     else if(i===4){print(x-15,y-43,30,31,j===1);rect(x-18,y-13,36,3,wood);}
     else if(i===5){page(x-19,y-32);rect(x+12,y-34,4,21,gold);rect(x+5,y-37,19,7,wood);}
     else{box(x-19,y-34,22,22,'#efc678',wood);box(x+4,y-27,17,15,'#ffd590',wood);rect(x-11,y-32,4,18,cream);}
     if(active===j)glow(x,y-19,32,gold);
   }
 }
 return {paint,palettes};
})();
