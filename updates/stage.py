"""Build the same lightweight static site for both Pages hosts."""
import shutil,os,json,re
from pathlib import Path
root=Path(__file__).resolve().parents[1]
out=root/'_site'
def cp(src,target=None):
 src=root/src; target=out/(target or src.relative_to(root))
 target.parent.mkdir(parents=True,exist_ok=True)
 if src.is_dir():shutil.copytree(src,target,dirs_exist_ok=True)
 else:shutil.copyfile(src,target)
if __name__=='__main__':
 if out.exists():shutil.rmtree(out)
 for f in ('index.html','.nojekyll','cases.js','studio.js','studio.css','harbour.svg','writer-tools.js','data','current','archive','press/status.json','press/recent.json','press/工具/閱讀快取','press/使用說明.md'):
  cp(f)
 if (root/'fresh.js').exists():cp('fresh.js')
 # The full Markdown archive and the export indices stay versioned in Git.
 # Monthly bundles serve the reader, keeping file counts low as years accumulate.
 for item in (out/'archive').rglob('*.pdf'):item.unlink()
 cp('press/公報檢索.html','press/index.html')
 (out/'press/公報檢索.html').write_text('<!doctype html><meta charset="utf-8"><script>location.replace("./"+location.search+location.hash)</script><a href="./">全年公報庫</a>')
 (out/'version.json').write_text(json.dumps({'commit':os.environ.get('CF_PAGES_COMMIT_SHA') or os.popen('git rev-parse HEAD').read().strip()}))
 for f in out.rglob('*'):
  if f.is_file() and f.stat().st_size>=25*1024**2:raise SystemExit('Too large: '+str(f))
 print('Pages:',len([f for f in out.rglob('*') if f.is_file()]),'assets')
