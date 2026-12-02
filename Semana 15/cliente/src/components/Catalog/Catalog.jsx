import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { categoryService, productService } from '../../services/catalog';

export default function Catalog({ canManage = true }) {
  const [categories, setCategories] = useState([]);
  const [category, setCategory] = useState('');
  const [products, setProducts] = useState(null);
  const [error, setError] = useState('');
  useEffect(() => {
    categoryService.list().then(setCategories).catch(() => setError('No se pudieron cargar las categorías.'));
  }, []);
  useEffect(() => {
    let active = true;
    setProducts(null);
    setError('');
    productService.list(category ? { category } : {}).then((data) => {
      if (active) setProducts(data);
    }).catch(() => {
      if (active) setError('No se pudo cargar el catálogo.');
    });
    return () => { active = false; };
  }, [category]);

  async function remove(id) {
    try {
      await productService.remove(id);
      setProducts((current) => current?.filter((product) => product.id !== id));
    } catch {
      setError('No se pudo eliminar el producto.');
    }
  }

  return <>
    <h1>Catálogo de tecnología</h1>
    <label>Categoría <select value={category} onChange={(event) => setCategory(event.target.value)}>
      <option value="">Todas</option>
      {categories.map((item) => <option key={item.id} value={item.id}>{item.name}</option>)}
    </select></label>
    {canManage && <Link className="action" to="/products/new">Agregar producto</Link>}
    {error && <p role="alert">{error}</p>}
    {!error && products === null && <p>Cargando productos…</p>}
    {products?.length === 0 && <p>Esta categoría no tiene productos.</p>}
    <section className="grid">
      {products?.map((product) => <article key={product.id}>
        {product.image && <img src={product.image.replace('http://localhost:5173/products/', '/products/')} alt={product.name} />}
        <p>{product.category.name}</p>
        <h2><Link to={`/products/${product.id}`}>{product.name}</Link></h2>
        <p>S/ {product.price} · {product.stock} en stock</p>
        {canManage && <><Link to={`/products/${product.id}/edit`}>Editar</Link>
          <button onClick={() => remove(product.id)}>Eliminar</button></>}
      </article>)}
    </section>
  </>;
}

