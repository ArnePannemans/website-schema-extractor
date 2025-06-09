import { DataModel, ReportConfig, SchemaDefinition, Field } from '@/types/schema';

export const generateJsonSchema = (dataModel: DataModel, reportConfig: ReportConfig): SchemaDefinition => {
  const fieldProperties: { [key: string]: any } = {};

  dataModel.fields.forEach((field: Field) => {
    const property: any = {};

    switch (field.type) {
      case 'Text':
        property.type = 'string';
        break;
      case 'Number':
        property.type = 'integer';
        break;
      case 'List of Text':
        property.type = 'array';
        property.items = { type: 'string' };
        break;
      case 'List of Numbers':
        property.type = 'array';
        property.items = { type: 'integer' };
        break;
    }

    if (field.description) {
      property.description = field.description;
    }

    fieldProperties[field.name] = property;
  });

  // Generate schema based on report type
  if (reportConfig.type === 'single') {
    // For single item, the properties are at the root level
    const schema: any = {
      title: dataModel.name,
      type: 'object',
      properties: fieldProperties
    };

    // Add description to the root object if provided
    if (reportConfig.description) {
      schema.description = reportConfig.description;
    }

    return schema;
  } else {
    // For list, wrap properties in an array under the specified key
    const listKey = reportConfig.listKeyName || 'schema_objects';
    const listProperty: any = {
      type: 'array'
    };

    // Add description to the list property if provided (before items for proper order)
    if (reportConfig.description) {
      listProperty.description = reportConfig.description;
    }

    // Add items definition
    listProperty.items = {
      type: 'object',
      properties: fieldProperties
    };

    return {
      title: dataModel.name,
      type: 'object',
      properties: {
        [listKey]: listProperty
      }
    };
  }
};
