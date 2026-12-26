import path from "node:path";
import type { NextConfig } from "next";

// The car list lives in /data, next to this folder.
const config: NextConfig = { turbopack: { root: path.join(__dirname, "..") }, devIndicators: false, outputFileTracingRoot: path.join(__dirname, "..") };

export default config;
