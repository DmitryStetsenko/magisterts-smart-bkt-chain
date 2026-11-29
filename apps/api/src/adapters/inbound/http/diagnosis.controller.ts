import { Body, Controller, Get, Param, Post, Query } from '@nestjs/common';
import { ApiOperation, ApiQuery, ApiTags } from '@nestjs/swagger';
import type {
  CohortCourseAuditReportDto,
  DiagnosisScope,
  StudentMentalModelReportDto,
} from '@sbc/types';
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

  @Get('students/me/portfolio')
  @ApiOperation({
    summary:
      'Constructive student cross-course portfolio with Time Decay (CONCEPT-05 Stage 2)',
  })
  @ApiQuery({ name: 'userId', required: false })
  @ApiQuery({ name: 'refresh', required: false })
  async getMyCrossCoursePortfolio(
    @Query('userId') userId?: string,
    @Query('refresh') refresh?: string,
  ): Promise<StudentMentalModelReportDto> {
    return this.diagnosisService.getCrossCoursePortfolioReport({
      studentId: userId,
      refresh: refresh === 'true',
      viewRole: 'STUDENT',
    });
  }

  @Get('students/:studentId/portfolio')
  @ApiOperation({
    summary:
      'Full teacher cross-course portfolio with Time Decay & Meta-Learning Transfer (CONCEPT-05 Stage 2)',
  })
  @ApiQuery({ name: 'refresh', required: false })
  async getStudentCrossCoursePortfolio(
    @Param('studentId') studentId: string,
    @Query('refresh') refresh?: string,
  ): Promise<StudentMentalModelReportDto> {
    return this.diagnosisService.getCrossCoursePortfolioReport({
      studentId,
      refresh: refresh === 'true',
      viewRole: 'TEACHER',
    });
  }

  @Get('courses/:courseId/cohort-audit')
  @ApiOperation({
    summary:
      'Cohort content quality audit: study paragraph detector & task discrimination index D (CONCEPT-04 / Stage 2)',
  })
  async getCourseCohortAudit(
    @Param('courseId') courseId: string,
  ): Promise<CohortCourseAuditReportDto> {
    return this.diagnosisService.getCohortCourseAudit(courseId);
  }
}
