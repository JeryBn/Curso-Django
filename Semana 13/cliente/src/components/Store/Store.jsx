import React from 'react';
import { Link, Route, Routes } from 'react-router-dom';
import Catalog from '../Catalog/Catalog';
import ProductForm from '../ProductForm/ProductForm';
import ProductDetail from '../ProductDetail/ProductDetail';
import '../../styles/store.css';

export default function Store() {
  return <div className="store"><nav><Link to="/store">Catálogo</Link>
    <Link to="/cinema">Cartelera</Link><Link to="/examenes">Exámenes</Link></nav>
    <main><Routes>
      <Route path="/store" element={<Catalog />} />
      <Route path="/products/new" element={<ProductForm />} />
      <Route path="/products/:id/edit" element={<ProductForm editing />} />
      <Route path="/products/:id" element={<ProductDetail />} />
    </Routes></main></div>;
}
