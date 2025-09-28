import React, { useState, useEffect } from "react";
import "./App.css";
import axios from "axios";

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

function App() {
  const [serverStatus, setServerStatus] = useState(null);
  const [loading, setLoading] = useState(true);
  const [lastUpdated, setLastUpdated] = useState(null);

  const fetchServerStatus = async () => {
    try {
      setLoading(true);
      const response = await axios.get(`${API}/server-status`);
      setServerStatus(response.data);
      setLastUpdated(new Date());
    } catch (error) {
      console.error('Error fetching server status:', error);
      setServerStatus({
        online: false,
        players_online: 0,
        max_players: 0,
        error_message: "Failed to connect to API"
      });
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchServerStatus();
    const interval = setInterval(fetchServerStatus, 30000); // Update every 30 seconds
    
    return () => clearInterval(interval);
  }, []);

  const formatPing = (ping) => {
    if (ping === null || ping === undefined) return 'N/A';
    return `${Math.round(ping)}ms`;
  };

  const formatLastUpdated = (date) => {
    if (!date) return '';
    return date.toLocaleTimeString();
  };

  return (
    <div className="app">
      <div className="container">
        {/* Header */}
        <header className="header">
          <div className="server-title">
            <h1 className="title">NITE</h1>
            <div className="subtitle">Minecraft Server Status</div>
          </div>
        </header>

        {/* Server Info Card */}
        <div className="server-card">
          <div className="server-info">
            <div className="server-address">
              <span className="label">Server:</span>
              <span className="value">sd-br1.blazebr.com:26681</span>
            </div>
            
            {loading && (
              <div className="loading">
                <div className="loading-spinner"></div>
                <span>Verificando status do servidor...</span>
              </div>
            )}
            
            {!loading && serverStatus && (
              <>
                <div className="status-grid">
                  <div className="status-item">
                    <div className="status-header">
                      <span className="status-dot ${serverStatus.online ? 'online' : 'offline'}"></span>
                      <span className="label">Status</span>
                    </div>
                    <span className={`value status-${serverStatus.online ? 'online' : 'offline'}`}>
                      {serverStatus.online ? 'ONLINE' : 'OFFLINE'}
                    </span>
                  </div>
                  
                  <div className="status-item">
                    <span className="label">Jogadores</span>
                    <span className="value players">
                      {serverStatus.players_online}/{serverStatus.max_players}
                    </span>
                  </div>
                  
                  <div className="status-item">
                    <span className="label">Ping</span>
                    <span className="value ping">
                      {formatPing(serverStatus.ping)}
                    </span>
                  </div>
                </div>
                
                {serverStatus.error_message && (
                  <div className="error-message">
                    {serverStatus.error_message}
                  </div>
                )}
                
                {serverStatus.motd && (
                  <div className="motd">
                    <span className="label">MOTD:</span>
                    <span className="value">{serverStatus.motd}</span>
                  </div>
                )}
              </>
            )}
          </div>
          
          <div className="last-updated">
            <span>Última atualização: {formatLastUpdated(lastUpdated)}</span>
            <button onClick={fetchServerStatus} className="refresh-btn" disabled={loading}>
              🔄
            </button>
          </div>
        </div>
        
        {/* Footer */}
        <footer className="footer">
          <p>Status atualizado automaticamente a cada 30 segundos</p>
        </footer>
      </div>
    </div>
  );
}

export default App;
