// Compatibility entry point; the portable generator preserves the reviewed XLSX.
import {spawnSync} from 'node:child_process';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
const script=path.join(path.dirname(fileURLToPath(import.meta.url)),'create_workbook.py');
const result=spawnSync(process.env.FSCR_PYTHON||'python3',[script,...process.argv.slice(2)],{stdio:'inherit'});
if(result.error)console.error('Workbook generation failed: '+result.error.message);
process.exitCode=result.status??1;
