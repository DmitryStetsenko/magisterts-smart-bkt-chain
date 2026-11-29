import { Body, Controller, Get, Param, Post, Query } from '@nestjs/common';
import { ApiOperation, ApiQuery, ApiTags } from '@nestjs/swagger';
import type { DiagnosisScope, StudentMentalModelReportDto } from '@sbc/types';
import {
  DiagnosisService,
  RecordExecutionSnapshotParams,
} from '../../../domain/diagnosis/diagnosis.service';

@ApiTags('Cognitive Diagnosis')
@Controller('diagnosis')
export class DiagnosisController {
  constructor(private readonly diagnosisService: DiagnosisService) {}

  @Get('students/me/courses/:courseId/mental-model')
  @ApiOperation({
    summary:
      'Constructive student view of Thinking Profile & Mental Model within a course (CONCEPT-05)',
  })
  @ApiQuery({ name: 'scope', required: false, enum: ['SESSION', 'MODULE', 'COURSE'] })
  @ApiQuery({ name: 'scopeTargetId', required: false })
  @ApiQuery({ name: 'userId', required: false })
  @ApiQuery({ name: 'refresh', required: false })
  async getMyCourseMentalModel(
    @Param('courseId') courseId: string,
    @Query('scope') scope?: DiagnosisScope,
    @Query('scopeTargetId') scopeTargetId?: string,
    @Query('userId') userId?: string,
    @Query('refresh') refresh?: string,
  ): Promise<StudentMentalModelReportDto> {
    return this.diagnosisService.getMentalModelReport({
      studentId: userId,
      courseIdOrSlug: courseId,
      scope: scope || 'COURSE',
      scopeTargetId,
      refresh: refresh === 'true',
      viewRole: 'STUDENT',
    });
  }

  @Get('students/:studentId/courses/:courseId/mental-model')
  @ApiOperation({
    summary:
      'Full teacher diagnostic view of student Thinking Profile & Mental Model within a course (CONCEPT-05)',
  })
  @ApiQuery({ name: 'scope', required: false, enum: ['SESSION', 'MODULE', 'COURSE'] })
  @ApiQuery({ name: 'scopeTargetId', required: false })
  @ApiQuery({ name: 'refresh', required: false })
  async getStudentCourseMentalModel(
    @Param('studentId') studentId: string,
    @Param('courseId') courseId: string,
    @Query('scope') scope?: DiagnosisScope,
    @Query('scopeTargetId') scopeTargetId?: string,
    @Query('refresh') refresh?: string,
  ): Promise<StudentMentalModelReportDto> {
    return this.diagnosisService.getMentalModelReport({
      studentId,
      courseIdOrSlug: courseId,
      scope: scope || 'COURSE',
      scopeTargetId,
      refresh: refresh === 'true',
      viewRole: 'TEACHER',
    });
  }

  @Post('execution-snapshot')
  @ApiOperation({
    summary: 'Record intermediate RUN_CODE test execution snapshot from Monaco editor',
  })
  async recordExecutionSnapshot(@Body() dto: RecordExecutionSnapshotParams) {
    return this.diagnosisService.recordExecutionSnapshot(dto);
  }
}
