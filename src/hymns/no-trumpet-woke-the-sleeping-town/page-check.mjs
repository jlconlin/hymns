// Compares index.html's voice arrays with hymn-notes.md, and its embedded ABC and lyrics with hymn.abc.
import fs from 'fs';
const html = fs.readFileSync('../../../public/hymns/no-trumpet-woke-the-sleeping-town/index.html','utf8'), md = fs.readFileSync('hymn-notes.md','utf8'), abc = fs.readFileSync('hymn.abc','utf8');
const grab = re => new Function('return ' + html.match(re)[1])();
const V = grab(/const VOICES = (\{[\s\S]*?\n\});/), VERSES = grab(/const VERSES = (\[[\s\S]*?\n\]);/);
const pc = {C:0,D:2,E:4,F:5,G:7,A:9,B:11}, dur = {q:1,h:2,'h.':3};
let bad = 0;
for (const [k,n] of [['S','Soprano'],['A','Alto'],['T','Tenor'],['B','Bass']]) {
  const line = md.match(new RegExp('^- '+n+': (.*)$','m'))[1].replace(/\([^)]*\)/g,'');
  const out = []; let tie = false;
  for (const m of line.matchAll(/([A-G])(b|-natural-)?(\d) (h\.|h|q)(~?)/g)) {
    const midi = 12*(+m[3]+1)+pc[m[1]]-(m[2]==='b'?1:0), d = dur[m[4]];
    if (tie) { if (out.at(-1)[0]!==midi) throw 'tie'; out.at(-1)[1]+=d; } else out.push([midi,d]);
    tie = m[5]==='~';
  }
  const sum = V[k].reduce((a,b)=>a+b[1],0), same = JSON.stringify(out)===JSON.stringify(V[k]);
  if (sum!==48||!same) bad++;
  console.log(n, 'notes', V[k].length, 'beats', sum, same?'matches':'DIFFERS');
}
const embedded = html.match(/id="hymn-abc">\n([\s\S]*?)\n<\/script>/)[1];
console.log('embedded ABC identical:', embedded.trim()===abc.trim());
const norm = s => s.replace(/<[^>]+>/g,' ').replace(/[-*_~|]/g,'').replace(/\s+/g,' ').trim();
const poems = [...md.matchAll(/^[1-4]\. (.*)$/gm)].map(m=>m[1].replace(/ \/ /g,' '));
const html4 = [...html.matchAll(/<p class="stanza"><span class="number">\d<\/span>(.*?)<\/p>/g)].map(m=>norm(m[1]));
VERSES.forEach((v,i)=>{ const syl=v.map(l=>l.split(/[ -]/).length).join('.'); console.log('verse',i+1,syl, norm(v.join(' '))===poems[i], html4[i]===poems[i]); });
process.exit(bad);
