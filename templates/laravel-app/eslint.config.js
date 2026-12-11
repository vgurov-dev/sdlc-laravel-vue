// Reference ESLint flat config for the Vue frontend (used by `npm run lint` in reusable-frontend-quality.yml).
// Copy to <app_dir>/eslint.config.js. Requires: eslint, @eslint/js, eslint-plugin-vue, globals (see package.scripts.json).
import js from '@eslint/js';
import pluginVue from 'eslint-plugin-vue';
import globals from 'globals';

export default [
    {
        ignores: ['vendor/**', 'public/build/**', 'node_modules/**'],
    },
    js.configs.recommended,
    ...pluginVue.configs['flat/essential'],
    {
        files: ['resources/js/**/*.{js,ts,vue}'],
        languageOptions: {
            globals: {
                ...globals.browser,
            },
        },
        rules: {
            'vue/multi-word-component-names': 'off',
            'no-console': 'off',
            'no-unused-vars': 'off',
            'vue/no-unused-vars': ['error', { ignorePattern: '^_' }],
        },
    },
    // Node-run unit tests of frontend helpers (adjust the glob to your layout):
    {
        files: ['resources/js/**/__tests__/**/*.{js,ts}'],
        languageOptions: {
            globals: {
                ...globals.node,
            },
        },
    },
];
