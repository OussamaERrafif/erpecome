const config = {
  schemaFile: 'http://localhost:8000/openapi.json',
  apiFile: './lib/store/services/emptyApi.ts',
  apiImport: 'emptySplitApi',
  outputFile: './lib/store/services/generatedApi.ts',
  exportName: 'generatedApi',
  hooks: true,
  tag: true,
};

module.exports = config;
