# -*- coding: utf-8 -*-

from odoo import models, fields, api, _
from odoo.exceptions import UserError, ValidationError, AccessError, MissingError



class AccountPaymentRegister(models.TransientModel):
    _inherit = "account.payment.register"

    apply_fee = fields.Boolean(string="Apply Fee", default=False)
    payment_fee = fields.Monetary(string="Apply Fee", currency_field='company_currency_id')
    fee_debit_account_id = fields.Many2one('account.account', string="Fee Debit account")
    fee_credit_account_id = fields.Many2one('account.account', string="Fee Credit account")

    @api.constrains('payment_fee')
    def constrains_payment_fee(self):
        for rec in self:
            if rec.apply_fee:
                if float(rec.payment_fee) < 0:
                    raise ValidationError(_("Payment Fee be grater than zero"))
                if float(rec.payment_fee)  == 0:
                    raise ValidationError(_("Payment Fee should be grater than zero"))

    def action_create_payments(self):
        if self.apply_fee:
            if float(self.payment_fee) < 0:
                raise ValidationError(_("Amount should be grater than zero"))
        res = super(AccountPaymentRegister, self).action_create_payments()
        if self.apply_fee:
            self._create_payment_fee_journal_entry()

    def _create_payments(self):
        res = super(AccountPaymentRegister, self).action_create_payments()
        if self.apply_fee and self.payment_fee > 0:
            pass
            # self._create_payment_fee_journal_entry(res)
        return res


    def _create_payment_fee_journal_entry(self):
        active_id = self._context.get('active_id')
        move_id = self.env['account.move'].browse(active_id)
        move_vals = {
            'ref': f'Payment Fee {move_id.partner_id.name} - {move_id.name }' ,
            'journal_id': self.journal_id.id,
            'line_ids': [
                (0, 0, {
                    'account_id': self.fee_debit_account_id.id,
                    'name': _('Payment fee %s') ,
                    'partner_id': self.partner_id.id,
                    'debit': self.payment_fee,
                    'credit': 0.0,
                }),
                (0, 0, {
                    'account_id': self.fee_credit_account_id.id,
                    'name': _('Payment fee %') ,
                    'credit': self.payment_fee,
                    'partner_id': self.partner_id.id,
                    'debit': 0.0,
                }),
            ]
        }
        move = self.env['account.move.line'].create(move_vals)
        move.action_post()



