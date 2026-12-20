import React from 'react';
import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom';
import { Layout } from './components/Layout';
import { HomePage } from './pages/HomePage';
import { ExplorerIndexPage } from './pages/ExplorerIndexPage';
import { CategoryPage } from './pages/CategoryPage';
import { ExploraPage } from './pages/ExploraPage';
import { DataSourcesPage } from './pages/DataSourcesPage';
import { AboutPage } from './pages/AboutPage';

export function App() {
  return (
    <BrowserRouter>
      <Layout>
        <Routes>
          <Route path="/" element={<HomePage />} />
          <Route path="/explorer" element={<ExplorerIndexPage />} />
          <Route path="/explorer/:categoryId" element={<CategoryPage />} />
          <Route path="/explora" element={<ExploraPage />} />
          <Route path="/sources" element={<DataSourcesPage />} />
          <Route path="/about" element={<AboutPage />} />
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </Layout>
    </BrowserRouter>
  );
}

export default App;
