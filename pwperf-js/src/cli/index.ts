#!/usr/bin/env node

import { Command } from 'commander';
import { runCommand } from './commands/run';
import { logger } from '../utils/logger';

const program = new Command();

program
  .name('pwperf')
  .description('Playwright Performance Testing Tool - JavaScript/TypeScript Edition')
  .version('2.0.0');

// Run command
program
  .command('run')
  .description('Run performance test')
  .requiredOption('--url <url>', 'Target URL to test')
  .option('-u, --vusers <number>', 'Number of virtual users', '1')
  .option('-d, --duration <number>', 'Test duration in seconds', '60')
  .option('-i, --interval <number>', 'Sampling interval in seconds', '2')
  .option('--timeout <number>', 'Request timeout in seconds', '30')
  .option('--headless', 'Run in headless mode', true)
  .option('--no-headless', 'Run in headed mode')
  .option('--tui', 'Enable TUI (Terminal User Interface) mode', false)
  .option('-o, --output <file>', 'Output file path')
  .option('--format <format>', 'Output format (html|json|pdf)', 'html')
  .option('--browser <browser>', 'Browser to use (chromium|firefox|webkit)', 'chromium')
  .option('--device <device>', 'Device to emulate')
  .option('--viewport <size>', 'Viewport size (e.g., 1920x1080)')
  .option('--user-agent <ua>', 'Custom user agent')
  .option('--debug', 'Enable debug logging')
  .option('--export-resources', 'Collect and export detailed resource timing data')
  .option('--resource-sampling-rate <number>', 'Resource collection sampling rate (1 = every sample)', '1')
  .option('--resource-types <types>', 'Filter resources by type (comma-separated: script,css,img,xhr,fetch)')
  .action(runCommand);

// Report command (placeholder for future)
program
  .command('report')
  .description('Generate report from test results')
  .argument('<input>', 'Input JSON file')
  .option('-o, --output <file>', 'Output file path')
  .option('--format <format>', 'Output format (html|json|pdf)', 'html')
  .action((input, options) => {
    logger.info('Report command not yet implemented');
    logger.info(`Input: ${input}`);
    logger.info(`Options:`, options);
  });

// Config command (placeholder for future)
program
  .command('config')
  .description('Manage configuration')
  .option('--init', 'Initialize configuration file')
  .option('--show', 'Show current configuration')
  .action((options) => {
    logger.info('Config command not yet implemented');
    logger.info(`Options:`, options);
  });

// Parse command line arguments
program.parse();

