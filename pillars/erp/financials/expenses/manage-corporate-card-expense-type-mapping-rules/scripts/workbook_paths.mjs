// Local workbook path preflight and exclusive output publication.
import fs from 'node:fs/promises';
import path from 'node:path';
import {spawnSync} from 'node:child_process';
import {fileURLToPath} from 'node:url';

async function noLinks(candidate){
  for(let p=candidate;;p=path.dirname(p)){
    try{if((await fs.lstat(p)).isSymbolicLink())throw new Error('Artifact paths must not contain symlinks');}
    catch(e){if(e.code!=='ENOENT')throw e;}
    if(p===path.dirname(p))break;
  }
}

async function newPath(candidate){
  await noLinks(candidate);
  try{await fs.lstat(candidate);throw new Error('Artifact destination already exists');}
  catch(e){if(e.code!=='ENOENT')throw e;}
}

export async function validateWorkbookPaths(outputValue,previewValue){
  const output=path.resolve(outputValue),preview=path.resolve(previewValue);
  let project=path.dirname(output),found=false;
  for(;;project=path.dirname(project)){
    const statePath=path.join(project,'state/project-state.json');
    try{
      await noLinks(statePath);
      const state=JSON.parse(await fs.readFile(statePath,'utf8'));
      if(state.project_id!==path.basename(project) || !['initialized','in_progress','blocked','ready_for_review'].includes(state.status)){
        throw new Error('Select an initialized project with an active authoring lifecycle');
      }
      found=true;break;
    }catch(e){if(e.code!=='ENOENT')throw e;}
    if(project===path.dirname(project))break;
  }
  if(!found)throw new Error('Initialized project state is required');
  const root=path.join(project,'artifacts')+path.sep;
  if(!output.startsWith(root) || !preview.startsWith(root)){
    throw new Error('Workbook and previews must remain in the selected project artifacts');
  }
  if(output===preview || output.startsWith(preview+path.sep) || preview.startsWith(output+path.sep)){
    throw new Error('Workbook and preview destinations must be separate');
  }
  await newPath(output);await newPath(preview);
  return {output,preview,project};
}

export async function validateWorkbookInput(value, project, roots) {
  const candidate = path.resolve(value);
  if (value.split(/[\\\\/]/).includes('..')
      || !roots.some(root => candidate.startsWith(path.join(project, root) + path.sep))) {
    throw new Error('Workbook sources must remain in the selected project');
  }
  await noLinks(candidate);
  if (!(await fs.stat(candidate)).isFile()) throw new Error('Select an existing workbook source file');
  return candidate;
}

export async function publishWorkbookFiles(python, output, preview, workbook, previews) {
  await validateWorkbookPaths(output, preview);
  const files = [{path: output, data: Buffer.from(workbook).toString('base64')}];
  for (const [name, content] of previews) {
    if (!/^[A-Za-z_]+\.png$/.test(name)) throw new Error('Invalid workbook preview filename');
    files.push({path: path.join(preview, name), data: Buffer.from(content).toString('base64')});
  }
  const publisher = fileURLToPath(new URL('./artifact_publication.py', import.meta.url));
  const result = spawnSync(python, ['-I', '-B', publisher, '--publish-stdin'], {
    input: JSON.stringify({files}), encoding: 'utf8', timeout: 60000,
  });
  if (result.status !== 0) throw new Error('Workbook and preview publication failed. Select fresh project paths.');
}
