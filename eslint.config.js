const tseslint = require('@typescript-eslint/eslint-plugin');
const parser = require('@typescript-eslint/parser');
module.exports = [{ files: ['src/**/*.ts','tests/**/*.ts'], languageOptions: { parser, parserOptions: { ecmaVersion: 2022, sourceType: 'commonjs' } }, plugins: { '@typescript-eslint': tseslint }, rules: { '@typescript-eslint/no-explicit-any': 'error', 'semi': ['error','always'], 'quotes': ['error','single'] } }];
