import React from 'react';

const PlaceholderPage = ({ title }) => (
  <div className="animate-slideUp">
    <div className="mb-6">
      <h2 className="text-2xl font-bold text-gray-900">{title}</h2>
      <p className="text-sm text-gray-400 mt-1">This page is under development</p>
    </div>
    <div className="flex flex-col items-center justify-center p-16 bg-white rounded-xl border-2 border-dashed border-gray-200 text-gray-400">
      <div className="text-5xl mb-4">🚧</div>
      <p className="text-base font-medium">{title} module coming soon...</p>
    </div>
  </div>
);

export default PlaceholderPage;