'use strict';

const ENTITIES = { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' };

function escapeHtml(value) {
  return String(value).replace(/[&<>"']/g, (char) => ENTITIES[char]);
}

function renderTemplate(template, values) {
  return template.replace(/\{\{([a-z]{1,40})\}\}/g, (_, name) => (
    Object.hasOwn(values, name) ? escapeHtml(values[name]) : ''
  ));
}

module.exports = { escapeHtml, renderTemplate };
