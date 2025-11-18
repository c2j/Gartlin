import { TestResult } from '../types/result';

/**
 * Resource data export interface
 */
export interface ResourceExportData {
  testInfo: {
    testName?: string;
    url: string;
    startTime: string;
    endTime: string;
    duration: number;
    config: {
      vusers: number;
      samplingInterval: number;
      browser?: string;
      headless: boolean;
    };
  };
  summary: {
    totalSamples: number;
    validSamples: number;
    failedSamples: number;
    successRate: number;
    avgResponseTime: number;
    totalResources: number;
    avgResourcesPerPage: number;
    totalTransferSize: number;
  };
  samples: Array<{
    sampleId: number;
    timestamp: number;
    workerId: number;
    url: string;
    success: boolean;
    statusCode?: number;
    pageMetrics: {
      responseTime: number;
      serverResponseTime?: number;
      domContentLoaded?: number;
      loadTime?: number;
      finishTime?: number;
      fcp?: number;
      lcp?: number;
      tti?: number;
      cls?: number;
    };
    resourceSummary?: {
      totalCount: number;
      totalTransferSize: number;
      totalEncodedSize: number;
      totalDecodedSize: number;
      cachedCount: number;
      byType: Record<string, number>;
    };
    resources?: Array<{
      url: string;
      type: string;
      protocol: string;
      startTime: number;
      endTime: number;
      duration: number;
      timing: {
        dnsTime: number;
        tcpTime: number;
        sslTime: number;
        waitTime: number;
        downloadTime: number;
      };
      size: {
        transferSize: number;
        encodedSize: number;
        decodedSize: number;
      };
      cached: boolean;
      compression: number;
    }>;
  }>;
}

/**
 * Resource exporter for detailed resource timing data
 */
export class ResourceExporter {
  /**
   * Export test results with resource details to JSON
   */
  exportToJSON(result: TestResult, pretty = true): string {
    const data = this.prepareExportData(result);
    return JSON.stringify(data, null, pretty ? 2 : 0);
  }

  /**
   * Export test results with resource details to CSV
   * Returns two CSV strings: page metrics and resource details
   */
  exportToCSV(result: TestResult): { pageMetrics: string; resourceDetails: string } {
    const pageMetrics = this.exportPageMetricsCSV(result);
    const resourceDetails = this.exportResourceDetailsCSV(result);
    return { pageMetrics, resourceDetails };
  }

  /**
   * Prepare export data structure
   */
  private prepareExportData(result: TestResult): ResourceExportData {
    const samplesWithResources = result.samples.filter((s) => s.resources && s.resources.length > 0);
    const totalResources = samplesWithResources.reduce((sum, s) => sum + (s.resources?.length || 0), 0);

    return {
      testInfo: {
        testName: `Performance Test - ${result.config.url}`,
        url: result.config.url,
        startTime: new Date(result.startTime).toISOString(),
        endTime: new Date(result.endTime).toISOString(),
        duration: result.duration,
        config: {
          vusers: result.config.vusers,
          samplingInterval: result.config.samplingInterval,
          browser: result.config.browser,
          headless: result.config.headless,
        },
      },
      summary: {
        totalSamples: result.summary.totalSamples,
        validSamples: result.summary.validSamples,
        failedSamples: result.summary.failedSamples,
        successRate: result.summary.successRate,
        avgResponseTime: result.summary.avgResponseTime,
        totalResources,
        avgResourcesPerPage: samplesWithResources.length > 0 ? totalResources / samplesWithResources.length : 0,
        totalTransferSize: samplesWithResources.reduce((sum, s) => sum + (s.resourceSummary?.totalTransferSize || 0), 0),
      },
      samples: result.samples
        .filter((s) => s.resources && s.resources.length > 0)
        .map((sample, index) => ({
          sampleId: index + 1,
          timestamp: sample.timestamp,
          workerId: sample.workerId,
          url: result.config.url,
          success: sample.success,
          statusCode: sample.statusCode,
          pageMetrics: {
            responseTime: sample.responseTime,
            serverResponseTime: sample.serverResponseTime,
            domContentLoaded: sample.domContentLoaded,
            loadTime: sample.load,
            finishTime: sample.finishTime,
            fcp: sample.fcp,
            lcp: sample.lcp,
            tti: sample.tti,
            cls: sample.cls,
          },
          resourceSummary: sample.resourceSummary,
          resources: sample.resources?.map((r) => ({
            url: r.url,
            type: r.type,
            protocol: r.protocol,
            startTime: r.startTime,
            endTime: r.endTime,
            duration: r.duration,
            timing: {
              dnsTime: r.dnsTime,
              tcpTime: r.tcpTime,
              sslTime: r.sslTime,
              waitTime: r.waitTime,
              downloadTime: r.downloadTime,
            },
            size: {
              transferSize: r.transferSize,
              encodedSize: r.encodedSize,
              decodedSize: r.decodedSize,
            },
            cached: r.cached,
            compression: r.compression,
          })),
        })),
    };
  }

  /**
   * Export page-level metrics to CSV
   */
  private exportPageMetricsCSV(result: TestResult): string {
    const headers = [
      'sampleId',
      'timestamp',
      'workerId',
      'url',
      'success',
      'statusCode',
      'responseTime',
      'serverResponseTime',
      'domContentLoaded',
      'loadTime',
      'finishTime',
      'fcp',
      'lcp',
      'tti',
      'cls',
      'resourceCount',
      'totalTransferSize',
      'cachedCount',
    ];

    const rows = result.samples
      .filter((s) => s.resources && s.resources.length > 0)
      .map((sample, index) => [
        index + 1,
        sample.timestamp,
        sample.workerId,
        result.config.url,
        sample.success,
        sample.statusCode || '',
        sample.responseTime.toFixed(1),
        sample.serverResponseTime?.toFixed(1) || '',
        sample.domContentLoaded?.toFixed(1) || '',
        sample.load?.toFixed(1) || '',
        sample.finishTime?.toFixed(1) || '',
        sample.fcp?.toFixed(1) || '',
        sample.lcp?.toFixed(1) || '',
        sample.tti?.toFixed(1) || '',
        sample.cls?.toFixed(3) || '',
        sample.resourceSummary?.totalCount || 0,
        sample.resourceSummary?.totalTransferSize || 0,
        sample.resourceSummary?.cachedCount || 0,
      ]);

    return [headers.join(','), ...rows.map((row) => row.join(','))].join('\n');
  }

  /**
   * Export resource-level details to CSV
   */
  private exportResourceDetailsCSV(result: TestResult): string {
    const headers = [
      'sampleId',
      'timestamp',
      'workerId',
      'pageUrl',
      'resourceUrl',
      'type',
      'protocol',
      'startTime',
      'endTime',
      'duration',
      'dnsTime',
      'tcpTime',
      'sslTime',
      'waitTime',
      'downloadTime',
      'transferSize',
      'encodedSize',
      'decodedSize',
      'cached',
      'compression',
    ];

    const rows: string[][] = [];
    result.samples
      .filter((s) => s.resources && s.resources.length > 0)
      .forEach((sample, sampleIndex) => {
        sample.resources?.forEach((resource) => {
          rows.push([
            String(sampleIndex + 1),
            String(sample.timestamp),
            String(sample.workerId),
            result.config.url,
            resource.url,
            resource.type,
            resource.protocol,
            resource.startTime.toFixed(1),
            resource.endTime.toFixed(1),
            resource.duration.toFixed(1),
            resource.dnsTime.toFixed(1),
            resource.tcpTime.toFixed(1),
            resource.sslTime.toFixed(1),
            resource.waitTime.toFixed(1),
            resource.downloadTime.toFixed(1),
            String(resource.transferSize),
            String(resource.encodedSize),
            String(resource.decodedSize),
            String(resource.cached),
            resource.compression.toFixed(2),
          ]);
        });
      });

    return [headers.join(','), ...rows.map((row) => row.join(','))].join('\n');
  }
}

