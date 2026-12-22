/**
 * PM2 Ecosystem Config Template — Master file for all bots
 * Location: /root/ecosystem.config.js
 * 
 * Usage: 
 *   pm2 start /root/ecosystem.config.js
 *   pm2 save --force
 * 
 * Bot Classification:
 * - DAEMON: autorestart=true, runs forever with internal while-true loop
 * - ONE-SHOT: autorestart=false + cron_restart, runs on schedule
 * - WEB DASHBOARD: Express.js server, autorestart=true
 */

module.exports = {
  apps: [
    // ===== GROFTY BOT (Canton Network) =====
    {
      name: 'grofty',
      script: 'bot.js',
      cwd: '/root/grofty-bot',
      autorestart: true,
      watch: false,
      max_restarts: 10,
      min_uptime: '30s',
      env: {
        NODE_ENV: 'production',
        PM2_LOG_DATE_FORMAT: 'YYYY-MM-DD HH:mm:ss Z'
      },
      error_file: '/root/grofty-bot/pm2-error.log',
      out_file: '/root/grofty-bot/pm2-out.log',
      log_date_format: 'YYYY-MM-DD HH:mm:ss Z',
      merge_logs: true,
      kill_timeout: 5000
    },
    {
      name: 'grofty-dash',
      script: 'dashboard-server.js',
      cwd: '/root/grofty-bot',
      autorestart: true,
      watch: false,
      max_restarts: 10,
      min_uptime: '30s',
      env: {
        NODE_ENV: 'production',
        PORT: 3100,
        PM2_LOG_DATE_FORMAT: 'YYYY-MM-DD HH:mm:ss Z'
      },
      error_file: '/root/grofty-bot/pm2-dash-error.log',
      out_file: '/root/grofty-bot/pm2-dash-out.log',
      log_date_format: 'YYYY-MM-DD HH:mm:ss Z',
      merge_logs: true,
      kill_timeout: 5000
    },

    // ===== GXT MINING BOT =====
    {
      name: 'gxt',
      script: 'bot.js',
      cwd: '/root/gxt-bot',
      autorestart: true,
      watch: false,
      max_restarts: 10,
      min_uptime: '30s',
      env: {
        NODE_ENV: 'production',
        PM2_LOG_DATE_FORMAT: 'YYYY-MM-DD HH:mm:ss Z'
      },
      error_file: '/root/gxt-bot/pm2-error.log',
      out_file: '/root/gxt-bot/pm2-out.log',
      log_date_format: 'YYYY-MM-DD HH:mm:ss Z',
      merge_logs: true,
      kill_timeout: 5000
    },
    {
      name: 'gxt-claim',
      script: 'claim.js',
      cwd: '/root/gxt-bot',
      autorestart: true,
      watch: false,
      max_restarts: 10,
      min_uptime: '30s',
      env: {
        NODE_ENV: 'production',
        PM2_LOG_DATE_FORMAT: 'YYYY-MM-DD HH:mm:ss Z'
      },
      error_file: '/root/gxt-bot/pm2-claim-error.log',
      out_file: '/root/gxt-bot/pm2-claim-out.log',
      log_date_format: 'YYYY-MM-DD HH:mm:ss Z',
      merge_logs: true,
      kill_timeout: 5000
    },

    // ===== INTERLINK BOT (Python) =====
    {
      name: 'interlink',
      script: 'bot.py',
      cwd: '/root/interlink-bot',
      interpreter: 'python3',
      autorestart: true,
      watch: false,
      max_restarts: 10,
      min_uptime: '30s',
      env: {
        PYTHONUNBUFFERED: '1',
        PM2_LOG_DATE_FORMAT: 'YYYY-MM-DD HH:mm:ss Z'
      },
      error_file: '/root/interlink-bot/pm2-error.log',
      out_file: '/root/interlink-bot/pm2-out.log',
      log_date_format: 'YYYY-MM-DD HH:mm:ss Z',
      merge_logs: true,
      kill_timeout: 10000
    },
    {
      name: 'interlink-web',
      script: 'server.js',
      cwd: '/root/interlink-bot',
      autorestart: true,
      watch: false,
      max_restarts: 10,
      min_uptime: '30s',
      env: {
        NODE_ENV: 'production',
        PORT: 3001,
        PM2_LOG_DATE_FORMAT: 'YYYY-MM-DD HH:mm:ss Z'
      },
      error_file: '/root/interlink-bot/pm2-web-error.log',
      out_file: '/root/interlink-bot/pm2-web-out.log',
      log_date_format: 'YYYY-MM-DD HH:mm:ss Z',
      merge_logs: true,
      kill_timeout: 5000
    },

    // ===== XREIGN BOT =====
    {
      name: 'xreign',
      script: 'bot.js',
      cwd: '/root/xreign-bot',
      autorestart: true,
      watch: false,
      max_restarts: 10,
      min_uptime: '30s',
      env: {
        NODE_ENV: 'production',
        PM2_LOG_DATE_FORMAT: 'YYYY-MM-DD HH:mm:ss Z'
      },
      error_file: '/root/xreign-bot/pm2-error.log',
      out_file: '/root/xreign-bot/pm2-out.log',
      log_date_format: 'YYYY-MM-DD HH:mm:ss Z',
      merge_logs: true,
      kill_timeout: 5000
    },
    {
      name: 'xreign-token-refresh',
      script: 'token-refresh-standalone.py',
      cwd: '/root/xreign-bot',
      interpreter: 'python3',
      autorestart: false,
      cron_restart: '*/10 * * * *', // every 10 minutes
      env: {
        PYTHONUNBUFFERED: '1',
        PM2_LOG_DATE_FORMAT: 'YYYY-MM-DD HH:mm:ss Z'
      },
      error_file: '/root/xreign-bot/pm2-refresh-error.log',
      out_file: '/root/xreign-bot/pm2-refresh-out.log',
      log_date_format: 'YYYY-MM-DD HH:mm:ss Z',
      merge_logs: true,
      kill_timeout: 30000
    },

    // ===== GRAM BOT =====
    {
      name: 'gram',
      script: 'ultimate-bot.js',
      cwd: '/root/gram-bot',
      autorestart: true,
      watch: false,
      max_restarts: 10,
      min_uptime: '30s',
      env: {
        NODE_ENV: 'production',
        PM2_LOG_DATE_FORMAT: 'YYYY-MM-DD HH:mm:ss Z'
      },
      error_file: '/root/gram-bot/pm2-error.log',
      out_file: '/root/gram-bot/pm2-out.log',
      log_date_format: 'YYYY-MM-DD HH:mm:ss Z',
      merge_logs: true,
      kill_timeout: 5000
    },

    // ===== ORBITION BOT =====
    {
      name: 'orbition',
      script: 'bot.js',
      cwd: '/root/orbition-bot',
      autorestart: true,
      watch: false,
      max_restarts: 10,
      min_uptime: '30s',
      env: {
        NODE_ENV: 'production',
        PM2_LOG_DATE_FORMAT: 'YYYY-MM-DD HH:mm:ss Z'
      },
      error_file: '/root/orbition-bot/pm2-error.log',
      out_file: '/root/orbition-bot/pm2-out.log',
      log_date_format: 'YYYY-MM-DD HH:mm:ss Z',
      merge_logs: true,
      kill_timeout: 5000
    },
    {
      name: 'orbition-dash',
      script: 'dashboard-server.js',
      cwd: '/root/orbition-bot',
      autorestart: true,
      watch: false,
      max_restarts: 10,
      min_uptime: '30s',
      env: {
        NODE_ENV: 'production',
        PORT: 3003,
        PM2_LOG_DATE_FORMAT: 'YYYY-MM-DD HH:mm:ss Z'
      },
      error_file: '/root/orbition-bot/pm2-dash-error.log',
      out_file: '/root/orbition-bot/pm2-dash-out.log',
      log_date_format: 'YYYY-MM-DD HH:mm:ss Z',
      merge_logs: true,
      kill_timeout: 5000
    },

    // ===== YESSAH MONITOR (Python) =====
    {
      name: 'yessah',
      script: 'monitor.py',
      cwd: '/root/yessah-monitor',
      interpreter: 'python3',
      autorestart: true,
      watch: false,
      max_restarts: 10,
      min_uptime: '30s',
      env: {
        PYTHONUNBUFFERED: '1',
        PM2_LOG_DATE_FORMAT: 'YYYY-MM-DD HH:mm:ss Z'
      },
      error_file: '/root/yessah-monitor/pm2-error.log',
      out_file: '/root/yessah-monitor/pm2-out.log',
      log_date_format: 'YYYY-MM-DD HH:mm:ss Z',
      merge_logs: true,
      kill_timeout: 10000
    },

    // ===== ROCKY BOT (Registration only - one shot) =====
    {
      name: 'rocky-register',
      script: 'register.js',
      cwd: '/root/rocky-bot',
      autorestart: false,
      watch: false,
      env: {
        NODE_ENV: 'production',
        PM2_LOG_DATE_FORMAT: 'YYYY-MM-DD HH:mm:ss Z'
      },
      error_file: '/root/rocky-bot/pm2-error.log',
      out_file: '/root/rocky-bot/pm2-out.log',
      log_date_format: 'YYYY-MM-DD HH:mm:ss Z',
      merge_logs: true,
      kill_timeout: 30000
    },

    // ===== TEMPLATE: ADD NEW BOT HERE =====
    // {
    //   name: 'new-bot',
    //   script: 'bot.js',  // or 'bot.py' with interpreter: 'python3'
    //   cwd: '/root/new-bot',
    //   autorestart: true,  // false for one-shot
    //   // cron_restart: '*/5 * * * *', // only if autorestart: false
    //   watch: false,
    //   max_restarts: 10,
    //   min_uptime: '30s',
    //   env: {
    //     NODE_ENV: 'production',
    //     // PORT: 3000,  // if web dashboard
    //     PM2_LOG_DATE_FORMAT: 'YYYY-MM-DD HH:mm:ss Z'
    //   },
    //   error_file: '/root/new-bot/pm2-error.log',
    //   out_file: '/root/new-bot/pm2-out.log',
    //   log_date_format: 'YYYY-MM-DD HH:mm:ss Z',
    //   merge_logs: true,
    //   kill_timeout: 5000
    // }
  ]
};