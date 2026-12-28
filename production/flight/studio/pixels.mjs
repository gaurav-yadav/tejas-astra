// Store fresh captures separately for each verification. A prior viewport
// run, including a concurrent run of the same suite, cannot supply its PNGs.
import {mkdtempSync,readdirSync,writeFileSync} from "node:fs";
import {join,basename} from "node:path";
import {spawnSync} from "node:child_process";
import {hash} from "../live3d/prepare.mjs";

export function beginPixels(root,base,suite,source) {
  const script={glass:"test-glass-pixels.py",effects:"test-exterior-pixels.py",panel:"test-pixels.py"}[suite];
  if (!script) throw Error("Unknown viewport comparison");
  const folder=mkdtempSync(join(base,"pixels-"+suite+"-"));
  const started=new Date().toISOString();
  const checker=join(root,"production","flight","studio",script);
  const digest=hash(checker);
  return {
    folder,
    verify() {
      const files=readdirSync(folder).filter(name=>name.endsWith(".png")).sort();
      if (!files.length || hash(checker)!==digest) throw Error("No new frames or the pixel checker changed");
      const captures=Object.fromEntries(files.map(name=>[name,hash(join(folder,name))]));
      const python=process.env.TEJAS_PYTHON || join(root,".venv","bin","python");
      const check=spawnSync(python,["-B",checker,folder],{encoding:"utf8",cwd:root,timeout:60000});
      if (check.status!==0) {
        console.error(check.stderr || check.error?.code,check.stdout);
        throw Error("Fresh "+suite+" comparison failed in "+basename(folder));
      }
      for (const file of files) {
        if (captures[file]!==hash(join(folder,file))) throw Error("Frame changed during pixel verification");
      }
      const report={suite,started,finished:new Date().toISOString(),source,checker:script,
        checkerSHA256:digest,captures,metrics:suite==="panel"?check.stdout.trim().split("\n"):JSON.parse(check.stdout)};
      writeFileSync(join(folder,"report.json"),JSON.stringify(report,null,2)+"\n",{flag:"wx"});
      console.error("PASS fresh viewport",suite,files.length,"captures in",basename(folder));
      return report;
    }
  };
}
