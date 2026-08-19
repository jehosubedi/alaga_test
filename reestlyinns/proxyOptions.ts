const common_site_config = require('../../../sites/common_site_config.json');
const { webserver_port } = common_site_config;

// The Frappe site this SPA talks to. Target the site host directly so the
// Host header is rewritten correctly and Frappe resolves the right site
// (it returns 404 for unknown hosts like localhost/127.0.0.1).
const SITE_NAME = 'reestlyinns.localhost';

export default {
	'^/(app|api|assets|files|private)': {
		target: `http://${SITE_NAME}:${webserver_port}`,
		changeOrigin: true,
		ws: true
	}
};
