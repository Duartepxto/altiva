import path from "node:path";
import type { NextConfig } from "next";

/** Set by `npm run pages`: the site as plain files, for a place without a server. */
const base = process.env.NEXT_PUBLIC_BASE;

// The car list lives in /data, next to this folder.
const config: NextConfig = {
  turbopack: { root: path.join(__dirname, "..") },
  devIndicators: false,
  outputFileTracingRoot: path.join(__dirname, ".."),
  ...(base !== undefined && { output: "export", basePath: base, trailingSlash: true, distDir: ".next-pages" }),
};

export default config;
