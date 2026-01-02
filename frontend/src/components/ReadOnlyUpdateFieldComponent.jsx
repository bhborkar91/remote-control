import { useEffect } from 'react';
import './FormRenderer.css';

const API_BASE_URL = 'http://localhost:5000';

function ReadOnlyUpdateFieldComponent({ field, value, onValueUpdate }) {
  useEffect(() => {
    if (!field.appname || !field.data_key) return;

    const pollData = async () => {
      try {
        const response = await fetch(
          `${API_BASE_URL}/apps/${field.appname}/data/${field.data_key}`,
          { credentials: 'include' }
        );
        
        if (response.ok) {
          const data = await response.json();
          onValueUpdate(field.name, data.result || '');
        }
      } catch (err) {
        console.error(`Error polling ${field.appname}/${field.data_key}:`, err);
      }
    };

    // Poll immediately, then every 5 seconds
    pollData();
    const interval = setInterval(pollData, 5000);

    // Cleanup interval on unmount
    return () => clearInterval(interval);
  }, [field.appname, field.data_key, field.name, onValueUpdate]);

  return (
    <div className="field">
      <label>{field.name}</label>
      <textarea
        value={value || ''}
        readOnly
        className="readonly"
        rows="10"
      />
    </div>
  );
}

export default ReadOnlyUpdateFieldComponent;
