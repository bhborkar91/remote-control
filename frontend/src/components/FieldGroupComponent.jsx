import './FormRenderer.css';

function FieldGroupComponent({ field, renderField }) {
  return (
    <div className="field-group">
      <h2>{field.name}</h2>
      {field.fields && field.fields.map(subField => renderField(subField))}
    </div>
  );
}

export default FieldGroupComponent;
