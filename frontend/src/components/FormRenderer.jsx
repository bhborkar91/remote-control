import { useState, useEffect } from 'react';
import './FormRenderer.css';

const API_BASE_URL = 'http://localhost:5000';

function FormRenderer({ data, onAction, loading }) {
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

  // Set up polling for readonly_update fields
  useEffect(() => {
    const extractReadonlyUpdateFields = (fields) => {
      const updateFields = [];
      if (!fields) return updateFields;
      
      fields.forEach(field => {
        if (field.type === 'group' && field.fields) {
          updateFields.push(...extractReadonlyUpdateFields(field.fields));
        } else if (field.type === 'readonly_update') {
          updateFields.push(field);
        }
      });
      
      return updateFields;
    };

    const updateFields = data ? extractReadonlyUpdateFields(
      data.type === 'group' ? data.fields : [data]
    ) : [];

    if (updateFields.length === 0) return;

    // Set up polling for each readonly_update field
    const intervals = updateFields.map(field => {
      const pollData = async () => {
        try {
          const response = await fetch(
            `${API_BASE_URL}/apps/${field.appname}/data/${field.data_key}`,
            { credentials: 'include' }
          );
          
          if (response.ok) {
            const data = await response.json();
            setFieldValues(prev => ({
              ...prev,
              [field.name]: data.result || ''
            }));
          }
        } catch (err) {
          console.error(`Error polling ${field.appname}/${field.data_key}:`, err);
        }
      };

      // Poll immediately, then every 5 seconds
      pollData();
      return setInterval(pollData, 5000);
    });

    // Cleanup intervals on unmount or when data changes
    return () => {
      intervals.forEach(interval => clearInterval(interval));
    };
  }, [data]);

  const handleFieldChange = (name, value) => {
    setFieldValues(prev => ({
      ...prev,
      [name]: value
    }));
  };

  const handleButtonClick = (button) => {
    // Create a copy of field values
    const requestData = { ...fieldValues };
    
    // Add button's parameter and value if they exist
    if (button.parameter) {
      requestData[button.parameter] = button.value;
    }
    
    onAction(button.action, button.method, requestData);
  };

  const renderField = (field) => {
    switch (field.type) {
      case 'string':
        return (
          <div key={field.name} className="field">
            <label>{field.name}</label>
            <input
              type="text"
              value={fieldValues[field.name] || ''}
              onChange={(e) => handleFieldChange(field.name, e.target.value)}
              disabled={loading}
            />
          </div>
        );

      case 'readonly':
        return (
          <div key={field.name} className="field">
            <label>{field.name}</label>
            <textarea
              value={fieldValues[field.name] || ''}
              readOnly
              className="readonly"
              rows="10"
            />
          </div>
        );

      case 'readonly_update':
        return (
          <div key={field.name} className="field">
            <label>{field.name}</label>
            <textarea
              value={fieldValues[field.name] || ''}
              readOnly
              className="readonly"
              rows="10"
            />
          </div>
        );

      case 'dropdown':
        return (
          <div key={field.name} className="field">
            <label>{field.name}</label>
            <select
              value={fieldValues[field.name] || ''}
              onChange={(e) => handleFieldChange(field.name, e.target.value)}
              disabled={loading}
            >
              {field.options && field.options.map(option => (
                <option key={option.key} value={option.key}>
                  {option.value}
                </option>
              ))}
            </select>
          </div>
        );

      case 'button':
        return (
          <button
            key={field.name}
            className="action-button"
            onClick={() => handleButtonClick(field)}
            disabled={loading}
          >
            {field.name}
          </button>
        );

      case 'group':
        return (
          <div key={field.name} className="field-group">
            <h2>{field.name}</h2>
            {field.fields && field.fields.map(subField => renderField(subField))}
          </div>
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
