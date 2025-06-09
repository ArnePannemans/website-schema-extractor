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

export interface SchemaDefinition {
  title: string;
  type: string;
  description?: string;
  properties: {
    [key: string]: {
      type: string;
      description?: string;
      items?: {
        type: string;
        properties?: {
          [key: string]: {
            type: string;
            description?: string;
            items?: {
              type: string;
            };
          };
        };
      };
    };
  };
}

export interface ExtractionRequest {
  url: string;
  schema_definition: SchemaDefinition;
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
