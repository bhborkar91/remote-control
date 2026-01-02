import './FormRenderer.css';

function StringFieldComponent({ field, value, onChange, disabled }) {
  return (
    <div className="field">
      <label>{field.name}</label>
      <input
        type="text"
        value={value || ''}
        onChange={(e) => onChange(field.name, e.target.value)}
        disabled={disabled}
      />
    </div>
  );
}

export default StringFieldComponent;
