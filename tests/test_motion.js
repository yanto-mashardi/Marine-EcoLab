const {initialMotion,motionStep}=require('../motion.js'), assert=require('assert'),{execFileSync}=require('child_process');
let s=initialMotion();for(let i=0;i<1200;i++)s=motionStep(s,i*.05,9,2,6,10);
const p=JSON.parse(execFileSync('python',['-c','import json;from motion import initial,step;s=initial();\nfor i in range(1200):s=step(s,i*.05,9,2,6,10)\nprint(json.dumps(s))'],{encoding:'utf8'}));for(let i=0;i<2;i++)for(let j=0;j<6;j++)assert(Math.abs(s[i][j]-p[i][j])<1e-8);
console.log('PASS: 6DOF parity');
