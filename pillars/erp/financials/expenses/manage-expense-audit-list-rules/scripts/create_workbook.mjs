// Compatibility entry point; generation uses the task's template and Python standard library.
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {spawnSync} from 'node:child_process';
const script = path.join(path.dirname(fileURLToPath(import.meta.url)), 'create_workbook.py');
const result = spawnSync(process.env.FSCR_PYTHON || 'python3', ['-B', script, ...process.argv.slice(2)], {stdio: 'inherit'});
if (result.error) console.error('Workbook generation could not start. Select the configured Python runtime.');
process.exitCode = result.status ?? 2;
