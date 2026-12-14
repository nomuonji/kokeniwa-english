/* Self-reported practice records. Pure functions are also exercised in Node. */
(function (root) {
  "use strict";
  const DAY = 86400000;
  const intervals = [1, 3, 7, 14, 30];
  const isPractice = p => typeof p === "string" &&
    /^\/(?:reading\/(?:\d+|articles\/[a-z0-9_-]+)|quiz\/\d+|vocab\/[a-z0-9_-]+|training\/[a-z0-9_-]+)\/$/.test(p) && p !== "/vocab/adult/";
  const isDate = d => typeof d === "string" && /^\d{4}-\d{2}-\d{2}$/.test(d) &&
    Number.isFinite(Date.parse(d)) && new Date(d).toISOString().slice(0,10) === d;
  function today(now = new Date()) {
    return [now.getFullYear(), String(now.getMonth()+1).padStart(2,"0"), String(now.getDate()).padStart(2,"0")].join("-");
  }
  function addDays(date, count) {
    if (!isDate(date)) throw new RangeError("Invalid date");
    return new Date(Date.parse(date) + count * DAY).toISOString().slice(0,10);
  }
  function clean(value) {
    const out = {records:{}, days:{}};
    if (!value || typeof value !== "object") return out;
    for (const [path, r] of Object.entries(value.records || {})) {
      if (!isPractice(path) || !r || !isDate(r.last) || !isDate(r.due) ||
          !Number.isInteger(r.stage) || r.stage < 0 || r.stage >= intervals.length ||
          typeof r.title !== "string") continue;
      out.records[path] = {title:r.title.slice(0,200), last:r.last, due:r.due, stage:r.stage};
    }
    for (const [date, paths] of Object.entries(value.days || {})) {
      if (isDate(date) && Array.isArray(paths)) out.days[date] = [...new Set(paths.filter(isPractice))];
    }
    return out;
  }
  function record(state, path, title, date, result) {
    if (!isPractice(path) || !isDate(date) || !["review","again"].includes(result)) throw new RangeError("Invalid practice");
    const next = clean(state), old = next.records[path];
    // Reviewing repeatedly on a single day must not jump the schedule.
    const stage = result === "again" ? 0 : old ? (old.last === date ? old.stage : Math.min(old.stage + 1, intervals.length - 1)) : 0;
    next.records[path] = {title:String(title).slice(0,200), last:date, due:addDays(date,intervals[stage]), stage};
    next.days[date] = [...new Set([...(next.days[date] || []),path])];
    const cutoff = addDays(date,-89);
    for (const key of Object.keys(next.days)) if (key < cutoff) delete next.days[key];
    return next;
  }
  function week(state,date) {
    const data = clean(state);
    return Array.from({length:7},(_,i)=>{const day=addDays(date,i-6);return {day,count:(data.days[day]||[]).length};});
  }
  function queues(state,date) {
    const rows=Object.entries(clean(state).records).map(([path,r])=>({path,...r}));
    const byDue=(a,b)=>a.due.localeCompare(b.due)||a.path.localeCompare(b.path);
    return {due:rows.filter(r=>r.due<=date).sort(byDue), upcoming:rows.filter(r=>r.due>date).sort(byDue),
            recent:rows.sort((a,b)=>b.last.localeCompare(a.last)||a.path.localeCompare(b.path)).slice(0,12)};
  }
  const api={isPractice,isDate,today,addDays,clean,record,week,queues};
  if (typeof module === "object" && module.exports) module.exports=api;
  else root.KokeniwaGarden=api;
})(typeof globalThis === "object" ? globalThis : this);
