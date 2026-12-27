// Builds the site as plain files for GitHub Pages: npm run pages. The result is in .next-pages, with nothing of the models or the tools.
import { spawnSync } from "node:child_process";
import { readdirSync, renameSync, rmSync, writeFileSync } from "node:fs";
import path from "node:path";

const base = process.argv[2] ?? "/altiva";
const { status } = spawnSync("npx next build", { shell: true, stdio: "inherit", env: { ...process.env, NEXT_PUBLIC_BASE: base } });
if (status) process.exit(status);

// On Windows Next puts the parts of a page that it loads ahead into folders, but the site asks for them with dots in the name
const flatten = (folder) => {
  for (const entry of readdirSync(folder, { withFileTypes: true })) {
    if (!entry.isDirectory()) continue;
    const inside = path.join(folder, entry.name);
    if (!entry.name.startsWith("__next.")) flatten(inside);
    else {
      for (const file of readdirSync(inside, { recursive: true, withFileTypes: true })) {
        if (file.isFile()) renameSync(path.join(file.parentPath, file.name), path.join(folder, [entry.name, ...path.relative(inside, path.join(file.parentPath, file.name)).split(path.sep)].join(".")));
      }
      rmSync(inside, { recursive: true });
    }
  }
};
flatten(".next-pages");
writeFileSync(".next-pages/.nojekyll", ""); // Pages would otherwise leave out the folders that begin with _
