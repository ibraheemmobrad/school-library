import type { Schema } from '@/shared/types/api';

export type Session = Schema<'SessionOutput'>;
export type SessionKind = Session['kind'];
export type StaffLoginInput = Schema<'StaffLoginInputRequest'>;
export type CodeLoginInput = Schema<'CodeLoginInputRequest'>;
