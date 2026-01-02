import './FormRenderer.css';

function ButtonComponent({ field, onClick, disabled }) {
  return (
    <button
      className="action-button"
      onClick={() => onClick(field)}
      disabled={disabled}
    >
      {field.name}
    </button>
  );
}

export default ButtonComponent;
