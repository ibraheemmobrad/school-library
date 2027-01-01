import type { Schema } from '@/shared/types/api';

export type Session = Schema<'SessionOutput'>;
export type SessionKind = Session['kind'];
export type StaffUser = Schema<'StaffUserOutput'>;
export type StaffLoginInput = Schema<'StaffLoginInputRequest'>;
export type CodeLoginInput = Schema<'CodeLoginInputRequest'>;

export type Capability = Schema<'CapabilityEnum'>;
