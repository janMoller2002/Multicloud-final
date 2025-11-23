'use client'; 

import { useState } from 'react';
import axios from 'axios';
import Image from 'next/image'; 

export default function HomePage() {
  const [file, setFile] = useState(null);
  const [filePreview, setFilePreview] = useState(null); 
  const [analysisResult, setAnalysisResult] = useState(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState(null);

  const handleFileChange = (e) => {
    const selectedFile = e.target.files[0];
    if (selectedFile) {
      setFile(selectedFile);
      setFilePreview(URL.createObjectURL(selectedFile));
      setAnalysisResult(null); 
      setError(null); 
    }
  };

  const handleSubmit = async (e) => {
  e.preventDefault();
  if (!file) {
    setError('Por favor, selecciona una imagen o video antes de analizar.');
    return;
  }

  setIsLoading(true);
  setError(null);
  setAnalysisResult(null);

  try {
    const formData = new FormData();
    formData.append('file', file);

    //  Aquí conectamos con backend Flask
    const response = await axios.post('http://127.0.0.1:5000/predict', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });

    // Guardamos el resultado que viene del backend
    setAnalysisResult(response.data.analisis_ia || 'No se obtuvo análisis de la IA.');
  } catch (err) {
    console.error(err);
    setError('Ocurrió un error al analizar la jugada. Verifica el servidor Flask.');
  } finally {
    setIsLoading(false);
  }
};


  return (
    <main className="flex min-h-screen flex-col items-center p-8 md:p-12 bg-gray-50 text-gray-900">
      
      {/* --- Encabezado --- */}
      <div className="w-full max-w-6xl mb-8 flex items-center justify-between">
        <div className="flex items-center">
          
          {/* CAMBIO: Usamos Image de Next.js para el logo de la pelota Molten */}
          <Image 
            src="/molten-5000.png" // Ruta de la imagen en la carpeta public
            alt="Pelota Molten Voleibol"
            width={40} // Ancho del logo, ajusta si es necesario
            height={40} // Alto del logo, ajusta si es necesario
            className="mr-4 object-contain" // Ajustes para que se vea bien
          />

          <h1 className="text-3xl md:text-4xl font-bold text-gray-900">
            Análisis de Jugadas de Voleibol
          </h1>
        </div>
        
        <div className="flex items-center ml-8 hidden md:flex"> 
            <span className="text-gray-600 text-lg mr-2">Powered by</span>
            <Image 
              src="/molten-logo.png" // Asumo que el logo simple de Molten sigue siendo molten-logo.png
              alt="Molten Logo"
              width={100} 
              height={30} 
              objectFit="contain" 
            />
        </div>
      </div>

      {/* --- Contenido Principal (2 Columnas) --- */}
      <div className="w-full max-w-6xl grid grid-cols-1 md:grid-cols-2 gap-8">
        
        {/* --- Columna 1: Subida y Formulario --- */}
        <div className="bg-white p-8 rounded-lg shadow-md border border-gray-200">
          <form onSubmit={handleSubmit}>
            <div className="mb-6">
              <label htmlFor="videoFile" className="block mb-3 text-lg font-medium text-gray-800">
                1. Sube tu jugada
              </label>
              <input 
                type="file" 
                id="videoFile"
                accept="video/mp4,video/quicktime"
                onChange={handleFileChange}
                className="block w-full text-sm text-gray-600 file:mr-4 file:py-2 file:px-4 file:rounded-full file:border-0 file:text-sm file:font-semibold file:bg-red-600 file:text-white hover:file:bg-red-500"
              />
            </div>
            
            <button 
              type="submit"
              disabled={isLoading || !file}
              className="w-full px-5 py-3 text-base font-medium text-center text-white bg-green-600 rounded-lg hover:bg-green-500 focus:ring-4 focus:ring-green-300 disabled:bg-gray-400 disabled:text-gray-100"
            >
              {isLoading ? 'Analizando...' : '2. Analizar Jugada'}
            </button>
          </form>

          {error && (
            <div className="mt-6 p-4 bg-red-100 text-red-800 rounded-lg border border-red-300"> 
              <strong>Error:</strong> {error}
            </div>
          )}
        </div>

        {/* --- Columna 2: Vista Previa y Resultados --- */}
        <div className="bg-white p-8 rounded-lg shadow-md border border-gray-200">
          <h2 className="text-2xl font-bold mb-4 text-gray-900">Visualización y Análisis</h2>
          
          <div className="mb-6">
            <h3 className="text-lg font-medium text-green-700 mb-2">Video Cargado:</h3>
            {filePreview ? (
              <video width="100%" controls src={filePreview} className="rounded-lg shadow-sm border border-gray-200">
                Tu navegador no soporta el tag de video.
              </video>
            ) : (
              <div className="w-full h-48 bg-gray-100 rounded-lg flex items-center justify-center text-gray-500 border border-gray-200">
                (Aquí se mostrará tu video)
              </div>
            )}
          </div>

          <div>
            <h3 className="text-lg font-medium text-green-700 mb-2">Resultados de la IA:</h3>
            {isLoading && (
              <div className="w-full h-32 bg-gray-100 rounded-lg flex items-center justify-center text-gray-500 animate-pulse border border-gray-200">
                Procesando en la nube...
              </div>
            )}
            
            {analysisResult && (
              <pre className="w-full h-auto bg-gray-100 p-4 rounded-md overflow-x-auto whitespace-pre-wrap text-gray-800 border border-gray-200">
                {JSON.stringify(analysisResult, null, 2)}
              </pre>
            )}

            {!isLoading && !analysisResult && (
               <div className="w-full h-32 bg-gray-100 rounded-lg flex items-center justify-center text-gray-500 border border-gray-200">
                (El análisis de la jugada aparecerá aquí)
              </div>
            )}
          </div>

        </div>
      </div>
    </main>
  );
}