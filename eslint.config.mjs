import js from "@eslint/js";
import globals from "globals";

export default [
  { ignores: ["public/vendor/**", ".wrangler/**"] },
  js.configs.recommended,
  { files: ["public/**/*.js"], languageOptions: { globals: globals.browser } },
  { files: ["worker.js"], languageOptions: { globals: globals.worker } },
  { files: ["scripts/**/*.mjs"], languageOptions: { globals: globals.node } },
];
