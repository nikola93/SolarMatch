import { defineConfigWithVueTs, vueTsConfigs } from '@vue/eslint-config-typescript'
import pluginVue from 'eslint-plugin-vue'
import { globalIgnores } from 'eslint/config'

export default defineConfigWithVueTs(
  { name: 'app/files-to-lint', files: ['**/*.{ts,vue}'] },
  // The API client is generated, so it is not ours to lint.
  globalIgnores(['dist/**', 'src/client/**']),
  pluginVue.configs['flat/essential'],
  vueTsConfigs.recommended,
)
