import{c as d,u as e,s,o as y,b as g,d as l,f as i,q as r,t as p,g as n,n as h,e as f}from"./index-CDCfbXDl.js";/**
 * @license lucide-vue-next v0.468.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const M=d("Building2Icon",[["path",{d:"M6 22V4a2 2 0 0 1 2-2h8a2 2 0 0 1 2 2v18Z",key:"1b4qmf"}],["path",{d:"M6 12H4a2 2 0 0 0-2 2v6a2 2 0 0 0 2 2h2",key:"i71pzd"}],["path",{d:"M18 9h2a2 2 0 0 1 2 2v9a2 2 0 0 1-2 2h-2",key:"10jefs"}],["path",{d:"M10 6h4",key:"1itunk"}],["path",{d:"M10 10h4",key:"tcdvrf"}],["path",{d:"M10 14h4",key:"kelpxr"}],["path",{d:"M10 18h4",key:"1ulq68"}]]);/**
 * @license lucide-vue-next v0.468.0 - ISC
 *
 * This source code is licensed under the ISC license.
 * See the LICENSE file in the root directory of this source tree.
 */const _=d("UserIcon",[["path",{d:"M19 21v-2a4 4 0 0 0-4-4H9a4 4 0 0 0-4 4v2",key:"975kel"}],["circle",{cx:"12",cy:"7",r:"4",key:"17ys0d"}]]),v=["title"],w={__name:"ScopeToggle",emits:["change"],setup(x,{emit:m}){const k=m;function o(t){if(s.scope!==t){s.scope=t;try{localStorage.setItem("pe-scope",t)}catch{}k("change",t)}}return(t,a)=>{var c;return(c=e(s).boot)!=null&&c.can_view_all?(y(),g("div",{key:0,class:"seg bg-panel",title:e(n)("Your own evaluations first; switch to see the whole company.")},[l("button",{class:h(["inline-flex items-center gap-1",{on:e(s).scope==="mine"}]),onClick:a[0]||(a[0]=u=>o("mine"))},[i(e(_),{class:"h-3.5 w-3.5"}),r(p(e(n)("Mine")),1)],2),l("button",{class:h(["inline-flex items-center gap-1",{on:e(s).scope==="all"}]),onClick:a[1]||(a[1]=u=>o("all"))},[i(e(M),{class:"h-3.5 w-3.5"}),r(p(e(n)("All company")),1)],2)],8,v)):f("",!0)}}};export{w as _};
