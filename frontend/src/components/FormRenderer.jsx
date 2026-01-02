import { useState, useEffect, useCallback } from 'react';
import './FormRenderer.css';
import StringFieldComponent from './StringFieldComponent';
import ReadOnlyFieldComponent from './ReadOnlyFieldComponent';
import ReadOnlyUpdateFieldComponent from './ReadOnlyUpdateFieldComponent';
import DropdownFieldComponent from './DropdownFieldComponent';
import ButtonComponent from './ButtonComponent';
import FieldGroupComponent from './FieldGroupComponent';

function FormRenderer({ data, onAction, loading, onRefresh }) {
  const [fieldValues, setFieldValues] = useState({});

  useEffect(() => {
    // Recursively extract field values from nested structures
    const extractFieldValues = (fields) => {
      const values = {};
      if (!fields) return values;
      
      fields.forEach(field => {
        if (field.type === 'group' && field.fields) {
          // Recursively process nested field groups
          Object.assign(values, extractFieldValues(field.fields));
        } else if (field.value !== undefined) {
          values[field.name] = field.value;
        }
      });
      
      return values;
    };

    // Initialize field values from data
    if (data) {
      let initialValues = {};
      if (data.type === 'group' && data.fields) {
        initialValues = extractFieldValues(data.fields);
      } else if (data.value !== undefined) {
        initialValues[data.name] = data.value;
      }
      setFieldValues(initialValues);
    }
  }, [data]);

  const handleFieldChange = useCallback((name, value) => {
    setFieldValues(prev => ({
      ...prev,
      [name]: value
    }));
  }, []);

  const handleButtonClick = useCallback((button) => {
    // Create a copy of field values
    const requestData = { ...fieldValues };
    
    // Add button's parameter and value if they exist
    if (button.parameter) {
      requestData[button.parameter] = button.value;
    }
    
    onAction(button.action, button.method, requestData);
  }, [fieldValues, onAction]);

  const renderField = (field) => {
    switch (field.type) {
      case 'string':
        return (
          <StringFieldComponent
            key={field.name}
            field={field}
            value={fieldValues[field.name]}
            onChange={handleFieldChange}
            disabled={loading}
          />
        );

      case 'readonly':
        return (
          <ReadOnlyFieldComponent
            key={field.name}
            field={field}
            value={fieldValues[field.name]}
          />
        );

      case 'readonly_update':
        return (
          <ReadOnlyUpdateFieldComponent
            key={field.name}
            field={field}
            value={fieldValues[field.name]}
            onValueUpdate={handleFieldChange}
            onRefresh={onRefresh}
          />
        );

      case 'dropdown':
        return (
          <DropdownFieldComponent
            key={field.name}
            field={field}
            value={fieldValues[field.name]}
            onChange={handleFieldChange}
            disabled={loading}
          />
        );

      case 'button':
        return (
          <ButtonComponent
            key={field.name}
            field={field}
            onClick={handleButtonClick}
            disabled={loading}
          />
        );

      case 'group':
        return (
          <FieldGroupComponent
            key={field.name}
            field={field}
            renderField={renderField}
          />
        );

      default:
        return null;
    }
  };

  if (!data) {
    return null;
  }

  return (
    <div className="form-renderer">
      {data.type === 'group' ? (
        <>
          <h2>{data.name}</h2>
          {data.fields && data.fields.map(field => renderField(field))}
        </>
      ) : (
        renderField(data)
      )}
    </div>
  );
}

export default FormRenderer;
