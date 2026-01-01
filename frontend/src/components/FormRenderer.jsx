import { useState, useEffect } from 'react';
import './FormRenderer.css';

function FormRenderer({ data, onAction, loading }) {
  const [fieldValues, setFieldValues] = useState({});

  useEffect(() => {
    // Initialize field values from data
    if (data && data.fields) {
      const initialValues = {};
      data.fields.forEach(field => {
        initialValues[field.name] = field.value || '';
      });
      setFieldValues(initialValues);
    }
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
