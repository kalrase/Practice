import {
  Button,
  Cell,
  CellGroup,
  Icon,
  Image as VanImage,
  Loading,
  NavBar,
  Tab,
  Tabs,
  Tabbar,
  TabbarItem,
  Form,
  Field,
  Checkbox,
  CheckboxGroup,
  Radio,
  RadioGroup,
  Popup,
  CountDown,
  Progress,
  Grid,
  GridItem,
  Tag,
  Empty,
  PullRefresh,
  List,
  Skeleton,
  Divider,
  ActionSheet,
  Picker,
  DatePicker,
  Uploader
} from 'vant'

// Dialog 和 Toast 是函数式组件，不需要注册
// 直接在组件中通过 import { Dialog, Toast } from 'vant' 使用

import 'vant/lib/index.css'

const components = [
  Button, Cell, CellGroup, Icon, VanImage, Loading,
  NavBar, Tab, Tabs, Tabbar, TabbarItem,
  Form, Field, Checkbox, CheckboxGroup, Radio, RadioGroup,
  Popup, CountDown, Progress,
  Grid, GridItem, Tag, Empty,
  PullRefresh, List, Skeleton, Divider,
  ActionSheet, Picker, DatePicker, Uploader
]

export function setupVant(app) {
  components.forEach(component => {
    app.use(component)
  })
}
