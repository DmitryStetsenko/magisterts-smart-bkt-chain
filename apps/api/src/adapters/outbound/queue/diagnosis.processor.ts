import { Processor, WorkerHost } from '@nestjs/bullmq';
import { Logger } from '@nestjs/common';
import { Job } from 'bullmq';
import { DIAGNOSIS_QUEUE_NAME } from './evaluation-queue.module';
import { DiagnosisService } from '../../../domain/diagnosis/diagnosis.service';

export interface DiagnosisJobPayload {
  studentId: string;
  courseId: string;
}

@Processor(DIAGNOSIS_QUEUE_NAME)
export class DiagnosisProcessor extends WorkerHost {
  private readonly logger = new Logger(DiagnosisProcessor.name);

  constructor(private readonly diagnosisService: DiagnosisService) {
    super();
  }

  async process(job: Job<DiagnosisJobPayload>): Promise<void> {
    const { studentId, courseId } = job.data;
    this.logger.log(
      `Recomputing student diagnosis snapshot (${job.id}) for user=${studentId}, course=${courseId}`,
    );
    try {
      await this.diagnosisService.recomputeAndPersistReport({
        studentId,
        courseId,
        scope: 'COURSE',
      });
    } catch (err) {
      this.logger.warn(
        `Diagnosis recompute skipped or failed for user=${studentId}: ${(err as Error).message}`,
      );
    }
  }
}
