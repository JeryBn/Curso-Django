import React from 'react';
import { createRoot } from 'react-dom/client';
import { HashRouter, Navigate, Route, Routes } from 'react-router-dom';
import App from './App.jsx';
import ExamWorkspace from './components/ExamWorkspace/ExamWorkspace.jsx';
import Store from './components/Store/Store.jsx';
import './styles/base.css';

createRoot(document.getElementById('root')).render(
  <HashRouter><Routes>
    <Route path="/" element={<Navigate to="/store" replace />} />
    <Route path="/cinema" element={<App />} />
    <Route path="/examenes/*" element={<ExamWorkspace />} />
    <Route path="*" element={<Store />} />
  </Routes></HashRouter>,
);
