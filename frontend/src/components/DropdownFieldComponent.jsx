import './FormRenderer.css';

function DropdownFieldComponent({ field, value, onChange, disabled }) {
  return (
    <div className="field">
      <label>{field.name}</label>
      <select
        value={value || ''}
        onChange={(e) => onChange(field.name, e.target.value)}
        disabled={disabled}
      >
        {field.options && field.options.map(option => (
          <option key={option.key} value={option.key}>
            {option.value}
          </option>
        ))}
      </select>
    </div>
  );
}

export default DropdownFieldComponent;
