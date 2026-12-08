// Експорт data.js + guide-meta.js + guide-data.js у _build/export.json для build_pages.py
const fs = require('fs'), path = require('path'), vm = require('vm');
const root = path.join(__dirname, '..');
const src = ['data.js', 'guide-meta.js', 'guide-data.js'].map(f => fs.readFileSync(path.join(root, f), 'utf8')).join('\n;\n');
const out = vm.runInNewContext(src + '\n;({CATS, INS, INS_FLOW, POPULAR, SERVICES, KOM_FAQ, GUIDE_EVENTS, GUIDE_SECTORS})', {});
fs.writeFileSync(process.argv[2] || path.join(__dirname, 'export.json'), JSON.stringify(out));
