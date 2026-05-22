// Element Plus component stubs
export const ElIcon = {
  template: '<span class="el-icon"><slot></slot></span>'
}

export const ElButton = {
  template: '<button v-on="$attrs" class="el-button"><slot></slot></button>',
  emits: ['click']
}

export const ElForm = {
  template: '<div class="el-form"><slot></slot></div>'
}

export const ElFormItem = {
  template: '<div class="el-form-item"><slot></slot></div>'
}

export const ElInput = {
  template: '<input v-bind="$attrs" class="el-input" />',
  props: ['modelValue'],
  emits: ['update:modelValue'],
  methods: {
    setValue(value) {
      this.$emit('update:modelValue', value)
    }
  }
}

export const ElSelect = {
  template: '<select v-bind="$attrs" class="el-select"><slot></slot></select>',
  props: ['modelValue'],
  emits: ['update:modelValue']
}

export const ElOption = {
  template: '<option class="el-option"><slot></slot></option>'
}

export const ElTable = {
  template: '<table class="el-table"><slot></slot></table>'
}

export const ElTableColumn = {
  template: '<th class="el-table-column"><slot></slot></th>'
}

export const ElTag = {
  template: '<span class="el-tag"><slot></slot></span>'
}

export const ElPagination = {
  template: '<div class="el-pagination"><slot></slot></div>'
}

export const ElCard = {
  template: '<div class="el-card"><slot></slot></div>'
}

export const ElEmpty = {
  template: '<div class="el-empty"><slot></slot></div>'
}

export const ElBadge = {
  template: '<div class="el-badge"><slot></slot></div>'
}