export const intervals=[1,3,7,14,30];
export function review(previous,success,now=new Date()){const stage=success?Math.min((previous?.stage??-1)+1,4):0;return {stage,due:new Date(now.getTime()+intervals[stage]*86400000).toISOString()};}
export function due(p,now=new Date()){return !!p?.due&&Date.parse(p.due)<=now.getTime();}
