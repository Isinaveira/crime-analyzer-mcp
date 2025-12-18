import React, { useEffect } from 'react';
import { MapContainer, TileLayer, Marker, Popup, useMap } from 'react-leaflet';
import 'leaflet/dist/leaflet.css';
import L from 'leaflet';
import { MapPin, Calendar, AlertTriangle } from 'lucide-react';

// Custom Marker Icon
import icon from 'leaflet/dist/images/marker-icon.png';
import iconShadow from 'leaflet/dist/images/marker-shadow.png';

let DefaultIcon = L.icon({
    iconUrl: icon,
    shadowUrl: iconShadow,
    iconSize: [25, 41],
    iconAnchor: [12, 41]
});

L.Marker.prototype.options.icon = DefaultIcon;

const MapView = ({ crimes }) => {
    const defaultPosition = [40.7128, -74.0060]; // NYC

    // Helper to get color based on severity
    const getMarkerColor = (category) => {
        switch(category) {
            case 'FELONY': return '#f43f5e'; // rose-500
            case 'MISDEMEANOR': return '#f59e0b'; // amber-500
            case 'VIOLATION': return '#3b82f6'; // blue-500
            default: return '#6b7280'; // gray-500
        }
    };

    // Create custom icon for each crime
    const createCustomIcon = (category) => {
        const color = getMarkerColor(category);
        return L.divIcon({
            className: 'custom-marker',
            html: `<div style="background-color: ${color}; width: 12px; height: 12px; border-radius: 50%; border: 2px solid white; box-shadow: 0 2px 4px rgba(0,0,0,0.3);"></div>`,
            iconSize: [12, 12],
            iconAnchor: [6, 6],
            popupAnchor: [0, -6]
        });
    };

    return (
        <MapContainer center={defaultPosition} zoom={11} style={{ height: '100%', width: '100%', zIndex: 0 }}>
            {/* Dark Mode CartoDB Map for better contrast */}
            <TileLayer
                url="https://{s}.basemaps.cartocdn.com/rastertiles/voyager/{z}/{x}/{y}{r}.png"
                attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors &copy; <a href="https://carto.com/attributions">CARTO</a>'
            />
            
            {crimes.map((crime) => (
                crime.location && (
                    <Marker 
                        key={crime._id} 
                        position={[crime.location.coordinates[1], crime.location.coordinates[0]]}
                        icon={createCustomIcon(crime.law_cat_cd)}
                    >
                        <Popup>
                            <div className="font-sans min-w-[220px]">
                                <div className="bg-indigo-600 text-white p-3 rounded-t-xl">
                                    <div className="flex justify-between items-start">
                                        <h3 className="font-bold text-sm uppercase tracking-wider flex items-center gap-2">
                                            <AlertTriangle size={14} />
                                            {crime.offense_desc || "Delito Desconocido"}
                                        </h3>
                                        <span className="text-[10px] bg-indigo-800 px-1.5 py-0.5 rounded text-indigo-200">
                                            #{crime.complaint_id}
                                        </span>
                                    </div>
                                </div>
                                <div className="p-4 bg-white rounded-b-xl shadow-sm">
                                    <div className="flex items-center gap-2 text-gray-600 mb-2">
                                        <Calendar size={14} className="text-indigo-500" />
                                        <span className="text-xs font-medium">
                                            {crime.date_time ? new Date(crime.date_time).toLocaleString() : 'Fecha no disponible'}
                                        </span>
                                    </div>
                                    <div className="flex items-start gap-2 text-gray-600">
                                        <MapPin size={14} className="text-indigo-500 mt-0.5" />
                                        <span className="text-xs leading-relaxed">
                                            {crime.premises_desc || 'Ubicación no especificada'}
                                            <br/>
                                            <span className="text-indigo-600 font-semibold mt-1 block">
                                                {crime.borough || "Zona desconocida"}
                                            </span>
                                        </span>
                                    </div>
                                </div>
                            </div>
                        </Popup>
                    </Marker>
                )
            ))}
        </MapContainer>
    );
};

export default MapView;
