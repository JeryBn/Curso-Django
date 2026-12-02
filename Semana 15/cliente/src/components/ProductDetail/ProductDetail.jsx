import React, { useEffect, useState } from 'react';
import { useParams } from 'react-router-dom';
import { productService } from '../../services/catalog';

export default function ProductDetail({ add }) {
  const { id } = useParams();
  const [product, setProduct] = useState(null);
  const [error, setError] = useState('');
  useEffect(() => {
    let active = true;
    setProduct(null);
    setError('');
    productService.get(id).then((data) => {
      if (active) setProduct(data);
    }).catch(() => {
      if (active) setError('No se pudo cargar el producto.');
    });
    return () => { active = false; };
  }, [id]);
  if (error) return <p role="alert">{error}</p>;
  if (!product) return <p>Cargando producto…</p>;
  return <article><h1>{product.name}</h1>
    {product.image && <img width="480" src={product.image.replace('http://localhost:5173/products/', '/products/')} alt={product.name} />}
    <p>{product.description}</p><p>S/ {product.price} · {product.stock} en stock</p>
    {add && <button disabled={!product.stock} onClick={() => add(product)}>Agregar al carrito</button>}
  </article>;
}

