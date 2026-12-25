'use strict';

const { parseQuery } = require('./query');
const { renderTemplate } = require('./template');
const { readInside } = require('./files');

module.exports = { parseQuery, readInside, renderTemplate };
