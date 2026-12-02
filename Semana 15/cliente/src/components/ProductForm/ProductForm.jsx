import React, { useEffect, useState } from 'react';
import { useNavigate, useParams } from 'react-router-dom';
import { categoryService, productService } from '../../services/catalog';

const initial = { name: '', description: '', price: '', stock: 0, image: '', category_id: '' };

export default function ProductForm({ editing = false }) {
  const { id } = useParams();
  const navigate = useNavigate();
  const [form, setForm] = useState(initial);
  const [categories, setCategories] = useState([]);
  const [error, setError] = useState('');
  const [ready, setReady] = useState(false);
  useEffect(() => {
    setReady(false);
    Promise.all([categoryService.list(), editing ? productService.get(id) : null])
      .then(([groups, product]) => {
        setCategories(groups);
        if (product) setForm({ ...initial, ...product, category_id: product.category.id });
        else setForm(initial);
        setReady(true);
      }).catch(() => setError('No se pudo cargar el formulario.'));
  }, [id, editing]);
  function change(event) {
    const { name, value } = event.target;
    setForm((current) => ({ ...current, [name]: value }));
  }
  async function submit(event) {
    event.preventDefault();
    const payload = Object.fromEntries(Object.keys(initial).map((key) => [key, form[key]]));
    try {
      if (editing) await productService.update(id, payload);
      else await productService.create(payload);
      navigate('/store');
    } catch {
      setError('No se pudo guardar. Revisa los datos ingresados.');
    }
  }
  return <><h1>{editing ? 'Editar producto' : 'Nuevo producto'}</h1>
    {error && <p role="alert">{error}</p>}
    {ready && <form onSubmit={submit}>
      <label>Nombre<input name="name" required value={form.name} onChange={change} /></label>
      <label>Descripción<textarea name="description" value={form.description} onChange={change} /></label>
      <label>Precio<input name="price" type="number" min="0" step="0.01" required value={form.price} onChange={change} /></label>
      <label>Existencias<input name="stock" type="number" min="0" required value={form.stock} onChange={change} /></label>
      <label>URL de imagen<input name="image" type="url" value={form.image} onChange={change} /></label>
      <label>Categoría<select name="category_id" value={form.category_id} onChange={change} required>
        <option value="">Selecciona una categoría</option>
        {categories.map((group) => <option key={group.id} value={group.id}>{group.name}</option>)}
      </select></label>
      <button>Guardar</button>
    </form>}</>;
}
