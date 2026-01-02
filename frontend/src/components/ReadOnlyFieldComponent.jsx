import './FormRenderer.css';

function ReadOnlyFieldComponent({ field, value }) {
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

export default ReadOnlyFieldComponent;
