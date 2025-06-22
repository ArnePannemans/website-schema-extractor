export interface Field {
  id: string;
  name: string;
  type: 'Text' | 'Number' | 'List of Text' | 'List of Numbers';
  description?: string;
}

export interface DataModel {
  name: string;
  fields: Field[];
}

export interface ReportConfig {
  title: string;
  type: 'single' | 'list';
  listKeyName?: string;
  description?: string;
}

// A generic type for a JSON Schema document.
export type SchemaDefinition = Record<string, any>;

export interface ExtractionRequest {
  url: string;
  schema_definition: SchemaDefinition;
  report_type: 'single' | 'list';
}

export interface ExtractionResult {
  [key: string]: any[];
}

export interface CompanyResult {
  url: string;
  status: 'pending' | 'loading' | 'success' | 'error';
  data?: ExtractionResult;
  error?: string;
  reportType?: string;
}

export interface CompanyResultsCollection {
  [url: string]: CompanyResult;
}
