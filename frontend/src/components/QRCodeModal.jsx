import { QRCodeSVG } from 'qrcode.react';
import './QRCodeModal.css';

function QRCodeModal({ url, onClose }) {
  const handleOverlayClick = (e) => {
    if (e.target === e.currentTarget) {
      onClose();
    }
  };

  return (
    <div className="qr-modal-overlay" onClick={handleOverlayClick}>
      <div className="qr-modal-content">
        <div className="qr-modal-header">
          <h2>Scan to Access</h2>
          <button className="qr-modal-close" onClick={onClose}>&times;</button>
        </div>
        <div className="qr-modal-body">
          <QRCodeSVG 
            value={url} 
            size={256}
            level="H"
            includeMargin={true}
          />
          <div className="qr-url-text">{url}</div>
        </div>
      </div>
    </div>
  );
}

export default QRCodeModal;
