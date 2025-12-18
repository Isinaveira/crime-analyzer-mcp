import React, { useState, useEffect } from 'react';
import { getCrimes } from '../services/api';
import MapView from '../components/MapView';
import ChatInterface from '../components/ChatInterface';
import Navbar from '../components/Navbar';
import Footer from '../components/Footer';
import '../components.css';

function DashboardPage() {
  const [crimes, setCrimes] = useState([]);
  const [loading, setLoading] = useState(true);
  const [selectedCategory, setSelectedCategory] = useState('ALL');

  useEffect(() => {
    const fetchCrimes = async () => {
      try {
        setLoading(true);
        // Increase limit to 2000 to see more data across boroughs
        const data = await getCrimes({ limit: 2000 });
        setCrimes(data);
      } catch (error) {
        console.error("Error fetching crimes:", error);
      } finally {
        setLoading(false);
      }
    };

    fetchCrimes();
  }, []);

  // Filter crimes based on selection
  const filteredCrimes = selectedCategory === 'ALL' 
    ? crimes 
    : crimes.filter(c => c.law_cat_cd === selectedCategory);

  return (
    <div className="dashboard-container">
      
      <Navbar />

      <div className="dashboard-content">
        
        {/* Left Column: Chat (1/3) */}
        <div className="sidebar">
           {/* Filter Bar */}
           <div className="filter-bar">
              <label className="filter-label">Filtrar por Gravedad</label>
              <select 
                value={selectedCategory}
                onChange={(e) => setSelectedCategory(e.target.value)}
                className="filter-select"
              >
                <option value="ALL">Todos los Delitos</option>
                <option value="FELONY">Felony (Grave)</option>
                <option value="MISDEMEANOR">Misdemeanor (Leve)</option>
                <option value="VIOLATION">Violation (Infracción)</option>
              </select>
           </div>
           <ChatInterface />
        </div>

        {/* Right Column: Map (2/3) */}
        <div className="map-container">
          {loading ? (
              <div className="map-loading">
                  <p>Cargando mapa...</p>
              </div>
          ) : (
            <MapView crimes={filteredCrimes} />
          )}
        </div>

      </div>

      <Footer />
    </div>
  );
}

export default DashboardPage;
